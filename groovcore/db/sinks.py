"""Ledger persistence sink — every sealed decision lands in Postgres.

Attached to the AuditLedger at boot when the database is live. The
in-memory hash chain remains the source of truth for verification;
Postgres is the durable replica that survives reboots (and feeds the
blockchain anchor + Grafana).
"""
from core.logging import get_logger
from db.client import Database

log = get_logger("groovcore.db.sinks")


def attach_ledger_sink(ledger, db: Database) -> None:
    """Wrap `ledger.append` so every seal is persisted AFTER it is hashed.

    Seal order is sacred: hash first, persist second — never the reverse.
    A persistence failure logs loudly but never unbinds a decree.
    """
    assert db.connected, "ledger sink requires a connected Database"
    original_append = ledger.append

    def append_and_persist(decision):
        audit_hash = original_append(decision)
        entry = ledger.entries()[-1]
        detail = decision.model_dump_json(exclude={"audit_hash", "anchored", "anchor_ref"})
        try:
            db.execute(
                """
                insert into groovcore.audit_ledger
                  (entry_id, action, actor, detail, previous_hash, audit_hash)
                values (%s, %s, %s, %s::jsonb, %s, %s)
                on conflict (entry_id) do nothing
                """,
                (entry["id"], entry["status"], decision.directive.issued_by,
                 detail, entry["previous"], entry["audit_hash"]))
            db.execute(
                """
                insert into groovcore.governance_decisions
                  (decision_id, directive, outcome, generational_score, counsel, seal)
                values (%s, %s, %s, %s, %s::jsonb, %s)
                on conflict (decision_id) do nothing
                """,
                (decision.id,
                 f"{decision.directive.domain}: {decision.directive.command}",
                 decision.status.value,
                 decision.counsel.generational_score if decision.counsel else None,
                 detail, decision.decree or None))
        except Exception as exc:
            # The seal stands — persistence failure must NEVER unbind a decree.
            log.error(f"ledger persist failed for {decision.id}: {exc}")
        return audit_hash

    ledger.append = append_and_persist
    log.info("ledger sink attached — seals now persist to postgres")
