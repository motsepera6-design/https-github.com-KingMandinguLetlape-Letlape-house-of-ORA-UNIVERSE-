"""Persistence layer tests — fakes stand in for the wire; no DB required."""
import json
import pytest
from db.client import Database
from db.sinks import attach_ledger_sink
from knowledge.pgstore import PgKnowledgeStore
from knowledge.store import Memory, embed
from governance.ledger import AuditLedger
from governance.models import (Directive, DecisionStatus, ElephantCounsel,
                               GenerationalImpact, GovernanceDecision, Verdict)


class FakeCursor:
    def __init__(self, rows=None, row=None):
        self._rows, self._row = rows or [], row
    def fetchall(self):
        return self._rows
    def fetchone(self):
        return self._row


class FakeConn:
    """Records every statement; serves canned rows keyed on SQL fragments."""
    def __init__(self, canned=None):
        self.calls = []
        self.canned = canned or {}
    def execute(self, sql, params=()):
        self.calls.append((sql, tuple(params)))
        for key, cur in self.canned.items():
            if key in sql:
                return cur
        return FakeCursor()
    def close(self):
        pass


def fake_db(canned=None):
    db = Database("postgresql://fake")
    db._conn = FakeConn(canned)
    return db


# ---------- Database client ----------

def test_disabled_without_dsn():
    db = Database("")
    assert not db.enabled
    assert db.connect() is False


def test_enabled_with_dsn_not_connected():
    db = Database("postgresql://x")
    assert db.enabled and not db.connected


def test_connect_failure_degrades_gracefully():
    db = Database("postgresql://nonexistent-host-invalid:1/db")
    assert db.connect() is False and not db.connected


def test_unconnected_execute_raises():
    with pytest.raises(AssertionError):
        Database("postgresql://x").execute("select 1")


# ---------- PgKnowledgeStore ----------

def test_pg_remember_inserts_with_vector():
    db = fake_db({"returning id": FakeCursor(row={"id": 7})})
    store = PgKnowledgeStore(db)
    mem = store.remember(Memory(namespace="elephant", content="the land never came back"))
    assert mem.id == "mem-000007"
    sql, params = db._conn.calls[0]
    assert "insert into groovcore.knowledge" in sql
    assert params[0] == "elephant"
    assert params[2] == "the land never came back"
    assert params[3].startswith("[") and params[3].endswith("]")


def test_pg_recall_cosine_query():
    rows = [{"id": 3, "namespace": "elephant", "content": "1899 precedent",
             "metadata": {}, "created_at": "2026-01-01", "score": 0.91}]
    db = fake_db({"select id, namespace": FakeCursor(rows=rows)})
    store = PgKnowledgeStore(db)
    hits = store.recall("what happened in 1899", namespace="elephant")
    assert len(hits) == 1
    assert hits[0].memory.content == "1899 precedent"
    assert hits[0].score == 0.91
    sql, params = db._conn.calls[0]
    assert "<=> " in sql and params[1] == "elephant"


def test_pg_count():
    db = fake_db({"count(*)": FakeCursor(row={"n": 42})})
    assert PgKnowledgeStore(db).count() == 42


def test_pg_store_requires_connection():
    with pytest.raises(AssertionError):
        PgKnowledgeStore(Database("postgresql://x"))


# ---------- Ledger sink ----------

def _decision():
    return GovernanceDecision(
        id="dec-1",
        directive=Directive(domain="land", command="sell ancestral land",
                            irreversible=True, impact=GenerationalImpact.MORTGAGES),
        status=DecisionStatus.BLOCKED_BY_VETO,
        counsel=ElephantCounsel(generational_score=0, verdict=Verdict.VETOED,
                                precedent="1899 — the land never came back"))


def test_sink_persists_both_tables():
    db = fake_db()
    ledger = AuditLedger()
    attach_ledger_sink(ledger, db)
    ledger.append(_decision())
    assert ledger.verify_chain()
    inserts = [c for c in db._conn.calls if "insert into" in c[0]]
    assert len(inserts) == 2
    assert "audit_ledger" in inserts[0][0]
    assert "governance_decisions" in inserts[1][0]
    # hash chain persisted: previous=GENESIS, hash matches memory chain
    assert inserts[0][1][4] == "GENESIS"
    assert inserts[0][1][5] == ledger.entries()[0]["audit_hash"]
    # decision fields land on the right columns
    assert inserts[1][1][1] == "land: sell ancestral land"
    assert inserts[1][1][2] == "BLOCKED_BY_VETO"
    assert inserts[1][1][3] == 0


def test_sink_failure_never_unbinds_decree():
    class ExplodingConn(FakeConn):
        def execute(self, sql, params=()):
            raise RuntimeError("db on fire")
    db = Database("postgresql://fake")
    db._conn = ExplodingConn()
    ledger = AuditLedger()
    attach_ledger_sink(ledger, db)
    h = ledger.append(_decision())   # must NOT raise
    assert h == ledger.entries()[0]["audit_hash"]
    assert ledger.verify_chain()
