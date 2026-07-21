"""Governance Engine — the constitutional pipeline.

Order of law (KGOSI_LAW):
  Law V   — constitution supreme: override attempts are DENIED outright
  Policy  — standing law (business/security/compliance) as data
  Law II  — nothing irreversible without Elephant counsel; the veto BINDS
  Law IV  — the decree is sealed by Kgosi Tau and the pride is aligned
  Audit   — every decision is hash-chained into the ledger and anchored
"""
import itertools
from core.logging import get_logger
from events.bus import get_event_bus
from events.types import Event, EventType
from governance import counsel as elephant
from governance.constitution import is_constitutional_assault
from governance.ledger import get_anchor, get_ledger
from governance.models import (
    DecisionStatus, Directive, GovernanceDecision, Verdict,
)
from policy.engine import get_policy_engine

log = get_logger("groovcore.governance")
_seq = itertools.count(1)

ROYAL_SPEECH_SEAL = "By royal will, let it stand."
ROYAL_SPEECH_DENY = "Mandingu constitutional law — DENIED."
ROYAL_SPEECH_VETO = "The long memory has spoken. The decree does not seal."


class GovernanceEngine:
    def __init__(self):
        self._decisions: dict[str, GovernanceDecision] = {}

    def command(self, directive: Directive) -> GovernanceDecision:
        decision = GovernanceDecision(
            id=f"gov-{next(_seq):06d}",
            directive=directive,
            status=DecisionStatus.SEALED,
        )
        get_event_bus().publish(Event(
            type=EventType.GOVERNANCE_DIRECTIVE, source="governance",
            payload={"id": decision.id, "domain": directive.domain,
                     "command": directive.command, "issued_by": directive.issued_by}))

        # ---- Law V: the constitution is supreme ----------------------
        if is_constitutional_assault(directive.command):
            decision.status = DecisionStatus.DENIED
            decision.reason = ROYAL_SPEECH_DENY
            return self._seal(decision, EventType.DECISION_VETOED)

        # ---- Policy Engine: standing law (business/security/compliance)
        policy_verdict = get_policy_engine().evaluate(directive)
        if policy_verdict.deny is not None:
            decision.status = DecisionStatus.DENIED
            decision.reason = (f"Policy {policy_verdict.deny.id} — "
                               f"{policy_verdict.deny.description}")
            return self._seal(decision, EventType.DECISION_VETOED)

        # ---- Law II: irreversible commands face the long memory ------
        counsel = elephant.consult(directive)
        decision.counsel = counsel
        if directive.irreversible or counsel.verdict == Verdict.VETOED:
            if counsel.verdict == Verdict.VETOED:
                decision.status = DecisionStatus.BLOCKED_BY_VETO
                decision.reason = (
                    f"{ROYAL_SPEECH_VETO} "
                    f"[score {counsel.generational_score}/100"
                    + (f" — precedent: {counsel.precedent}]" if counsel.precedent else "]"))
                return self._seal(decision, EventType.DECISION_VETOED)

        # ---- Law IV: Kgosi Tau seals the decree -----------------------
        # Policy cautions attach to the seal; score adjustments shift counsel.
        if policy_verdict.score_delta:
            counsel.generational_score = max(
                0, min(100, counsel.generational_score + policy_verdict.score_delta))
        if counsel.verdict == Verdict.CAUTIONED or policy_verdict.cautions:
            decision.status = DecisionStatus.CAUTION_SEALED
        caution_notes = ([f"Elephant score {counsel.generational_score}/100"]
                         if counsel.verdict == Verdict.CAUTIONED else [])
        caution_notes += [f"Policy {r.id}: {r.description}"
                          for r in policy_verdict.cautions]
        decision.decree = (
            f"{ROYAL_SPEECH_SEAL} [{directive.domain}] {directive.command} "
            f"— sealed by Kgosi Tau under Mandingu law."
            + (f" CAUTION: {'; '.join(caution_notes)}." if caution_notes else ""))
        decision.reason = "decree sealed"
        return self._seal(decision, EventType.DECISION_APPROVED)

    def _seal(self, decision: GovernanceDecision, event_type: EventType) -> GovernanceDecision:
        """Every decision — approved, vetoed, or denied — enters the ledger."""
        ledger = get_ledger()
        ledger.append(decision)
        decision.anchor_ref = get_anchor().anchor(decision.audit_hash)
        decision.anchored = True
        self._decisions[decision.id] = decision
        get_event_bus().publish(Event(
            type=event_type, source="governance",
            payload={"id": decision.id, "status": decision.status.value,
                     "score": decision.counsel.generational_score if decision.counsel else None,
                     "audit_hash": decision.audit_hash}))
        log.info(f"{decision.id} -> {decision.status.value}")
        return decision

    def get(self, decision_id: str) -> GovernanceDecision:
        if decision_id not in self._decisions:
            raise KeyError(f"decision '{decision_id}' unknown")
        return self._decisions[decision_id]

    def list_decisions(self, status: str | None = None) -> list[GovernanceDecision]:
        out = list(self._decisions.values())
        return [d for d in out if d.status == status] if status else out


_engine: GovernanceEngine | None = None


def get_engine() -> GovernanceEngine:
    global _engine
    if _engine is None:
        _engine = GovernanceEngine()
    return _engine


def reset_engine() -> None:
    global _engine
    _engine = None
