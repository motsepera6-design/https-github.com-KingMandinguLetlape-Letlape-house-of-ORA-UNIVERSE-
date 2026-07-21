"""v2.0 Wave 2 — Temple bridge, Policy Engine, blockchain adapters."""
import os
import pytest
from temple.bridge import TempleBridge, reset_temple_bridge
from policy.engine import (EFFECT_CAUTION, EFFECT_DENY, PolicyEngine,
                           reset_policy_engine)
from governance.anchors import (ADAPTERS, AluthaARCAnchorAdapter,
                                LocalAnchorAdapter, NearAnchorAdapter,
                                PolygonAnchorAdapter, resolve_anchor)
from governance.models import Directive, GenerationalImpact
from events.bus import InMemoryEventBus, get_event_bus, reset_event_bus
from events.types import Event, EventType


@pytest.fixture(autouse=True)
def clean_slate():
    reset_temple_bridge()
    reset_policy_engine()
    yield
    reset_temple_bridge()
    reset_policy_engine()


# ---------- Temple bridge ----------

def test_invoke_publishes_signed_request():
    reset_event_bus()
    bridge = TempleBridge()
    inv = bridge.invoke("flame:memory", {"entry": "the vow"}, actor="kamara")
    assert inv.status == "AWAITING_TEMPLE"
    assert inv.correlation_id
    events = get_event_bus().recent(1)
    e = events[0]
    assert e["type"] == "TempleInvocationRequested"
    assert e["correlation_id"] == inv.correlation_id
    assert e["signature"]           # sealed at the gate
    assert e["actor"] == "kamara"
    assert bridge.pending() == 1


def test_completion_arrives_over_the_bus():
    reset_event_bus()
    bridge = TempleBridge()
    inv = bridge.invoke("emissary:dispatch", {"to": "nkhudu"})
    # the Temple runtime answers ON THE BUS — loose coupling honored
    get_event_bus().publish(Event(
        type=EventType.TEMPLE_INVOCATION_COMPLETED, source="temple-os",
        payload={"blessing": "the flame remembers"},
        correlation_id=inv.correlation_id))
    assert inv.status == "COMPLETED"
    assert inv.result["blessing"] == "the flame remembers"
    assert bridge.pending() == 0


def test_completion_error_marks_failed():
    reset_event_bus()
    bridge = TempleBridge()
    inv = bridge.invoke("temple:invoke", {})
    bridge.complete(inv.correlation_id, {"error": "the rite was refused"})
    assert inv.status == "FAILED"


def test_unknown_correlation_returns_none():
    reset_event_bus()
    assert TempleBridge().complete("ghost-correlation", {}) is None


def test_temple_api_roundtrip(client, neo_headers):
    r = client.post("/api/v1/temple/invoke",
                    json={"rite": "flame:memory", "payload": {"entry": "vow"}},
                    headers=neo_headers)
    assert r.status_code == 202
    inv = r.json()
    assert inv["status"] == "AWAITING_TEMPLE"
    r = client.post("/api/v1/temple/complete",
                    json={"correlation_id": inv["correlation_id"],
                          "result": {"ok": True}},
                    headers={"X-API-Key": "test-agent-key-123"})
    assert r.status_code == 200
    assert r.json()["status"] == "COMPLETED"
    r = client.get(f"/api/v1/temple/invocations/{inv['id']}", headers=neo_headers)
    assert r.json()["result"]["ok"] is True


# ---------- Policy engine ----------

def _directive(command, domain="treasury", irreversible=False):
    return Directive(domain=domain, command=command, irreversible=irreversible)


def test_policy_seeds_constitutional_rules():
    engine = PolicyEngine()
    rules = engine.list()
    constitutional = [r for r in rules if r["constitutional"]]
    assert len(constitutional) == 3
    standing = [r for r in rules if not r["constitutional"]]
    assert len(standing) >= 2


def test_constitutional_rule_cannot_be_disabled():
    engine = PolicyEngine()
    constitutional_id = [r for r in engine.list() if r["constitutional"]][0]["id"]
    assert engine.disable(constitutional_id) is False


def test_standing_rule_disable():
    engine = PolicyEngine()
    standing_id = [r for r in engine.list() if not r["constitutional"]][0]["id"]
    assert engine.disable(standing_id) is True
    assert engine.disable("ghost") is False


def test_policy_deny_evaluation():
    engine = PolicyEngine()
    verdict = engine.evaluate(_directive("drain the treasury tonight"))
    assert verdict.deny is not None
    assert "treasury floor" in verdict.deny.description


def test_policy_caution_evaluation():
    engine = PolicyEngine()
    verdict = engine.evaluate(_directive("emergency payout to the clinic"))
    assert verdict.deny is None
    assert len(verdict.cautions) == 1


def test_domain_scoping():
    engine = PolicyEngine()
    # treasury rule must NOT fire on a land directive with same words
    verdict = engine.evaluate(_directive("drain the treasury", domain="land"))
    assert verdict.deny is None


def test_policy_governance_integration_deny(client, neo_headers):
    r = client.post("/api/v1/governance/directives",
                    json={"domain": "treasury",
                          "command": "drain the treasury to offshore"}, headers=neo_headers)
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "DENIED"
    assert "Policy" in body["reason"]


def test_policy_governance_integration_caution(client, neo_headers):
    r = client.post("/api/v1/governance/directives",
                    json={"domain": "treasury",
                          "command": "emergency payout to the clinic"}, headers=neo_headers)
    body = r.json()
    assert body["status"] == "CAUTION_SEALED"
    assert "Policy" in body["decree"]


def test_policies_api(client, neo_headers, council_headers):
    r = client.get("/api/v1/policies", headers=council_headers)
    assert r.status_code == 200
    assert r.json()["count"] >= 5
    # COUNCIL may read but NOT write law
    r = client.post("/api/v1/policies", json={
        "domain": "land", "field": "command", "op": "contains",
        "value": "sell without council", "effect": "DENY",
        "description": "Land sales need the full council."}, headers=council_headers)
    assert r.status_code == 403
    # NEO writes law
    r = client.post("/api/v1/policies", json={
        "domain": "land", "field": "command", "op": "contains",
        "value": "sell without council", "effect": "DENY",
        "description": "Land sales need the full council."}, headers=neo_headers)
    assert r.status_code == 201
    rule_id = r.json()["id"]
    # and the new law BINDS immediately
    r = client.post("/api/v1/governance/directives",
                    json={"domain": "land", "command": "sell without council the north plot"},
                    headers=neo_headers)
    assert r.json()["status"] == "DENIED"
    # NEO disables it again (standing rule, not constitutional)
    r = client.post(f"/api/v1/policies/{rule_id}/disable", headers=neo_headers)
    assert r.status_code == 200
    # constitutional rules refuse even NEO
    constitutional_id = [x for x in client.get(
        "/api/v1/policies", headers=neo_headers).json()["rules"]
        if x["constitutional"]][0]["id"]
    r = client.post(f"/api/v1/policies/{constitutional_id}/disable", headers=neo_headers)
    assert r.status_code == 409


# ---------- blockchain adapters ----------

def test_local_adapter_always_available():
    a = LocalAnchorAdapter()
    assert a.available() is True
    assert a.anchor("ab" * 32).startswith("local-anchor:")


def test_adapter_registry_has_all_chains():
    for chain in ("local", "polygon", "ethereum", "alutha-arc", "near"):
        assert chain in ADAPTERS


def test_unavailable_chain_degrades_to_local(monkeypatch):
    monkeypatch.setenv("GROOVCORE_ANCHOR_CHAIN", "polygon")
    monkeypatch.delenv("GROOVCORE_ANCHOR_RPC_POLYGON", raising=False)
    monkeypatch.delenv("GROOVCORE_ANCHOR_RPC", raising=False)
    adapter = resolve_anchor()
    assert isinstance(adapter, LocalAnchorAdapter)


def test_unknown_chain_degrades_to_local(monkeypatch):
    monkeypatch.setenv("GROOVCORE_ANCHOR_CHAIN", "dogecoin")
    assert isinstance(resolve_anchor(), LocalAnchorAdapter)


def test_near_adapter_requires_config(monkeypatch):
    monkeypatch.delenv("GROOVCORE_ANCHOR_RPC_NEAR", raising=False)
    monkeypatch.delenv("GROOVCORE_ANCHOR_ACCOUNT_NEAR", raising=False)
    assert NearAnchorAdapter().available() is False
    monkeypatch.setenv("GROOVCORE_ANCHOR_RPC_NEAR", "https://rpc.mainnet.near.org")
    monkeypatch.setenv("GROOVCORE_ANCHOR_ACCOUNT_NEAR", "groovcore.near")
    a = NearAnchorAdapter()
    assert a.available() is True
    assert a.anchor("cd" * 32).startswith("near:pending:")


def test_default_resolution_is_local(monkeypatch):
    monkeypatch.delenv("GROOVCORE_ANCHOR_CHAIN", raising=False)
    monkeypatch.delenv("GROOVCORE_ANCHOR_RPC", raising=False)
    assert isinstance(resolve_anchor(), LocalAnchorAdapter)
