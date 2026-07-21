"""v2.0 Wave 1 — plugin runtime, capability registry, event envelopes."""
import pytest
from kernel.plugin import GroovcorePlugin, PluginContext, PluginState
from kernel.manager import PluginManager
from kernel.capabilities import CapabilityRegistry
from kernel.builtin import BUILTIN_PLUGINS
from events.types import Event, EventType
from events.bus import InMemoryEventBus

SECRET = "test-realm-key"


class DummyPlugin(GroovcorePlugin):
    name = "dummy"
    kind = "temple"

    def capabilities(self):
        return ["temple:invoke", "oracle:lookup"]

    def version(self):
        return "2.0.0"


class ExplodingPlugin(DummyPlugin):
    name = "exploding"

    def start(self):
        raise RuntimeError("temple fire")


# ---------- plugin lifecycle ----------

def test_plugin_lifecycle_transitions():
    p = DummyPlugin()
    assert p.state == PluginState.REGISTERED
    p.initialize(PluginContext())
    assert p.state == PluginState.INITIALIZED
    p.start()
    assert p.state == PluginState.RUNNING
    assert p.health()["ok"] is True
    p.stop()
    assert p.state == PluginState.STOPPED
    assert p.health()["ok"] is False


def test_plugin_introspection():
    p = DummyPlugin()
    assert p.capabilities() == ["temple:invoke", "oracle:lookup"]
    assert p.version() == "2.0.0"


# ---------- manager ----------

def test_manager_register_idempotent():
    m = PluginManager()
    m.register(DummyPlugin())
    m.register(DummyPlugin())
    assert len(m.list()) == 1


def test_manager_failure_isolation():
    m = PluginManager()
    m.register(DummyPlugin())
    m.register(ExplodingPlugin())
    m.initialize_all(PluginContext())
    m.start_all()
    health = m.health_all()
    assert health["plugins"]["dummy"]["ok"] is True
    assert health["plugins"]["exploding"]["state"] == "FAILED"
    assert health["ok"] is False
    assert health["running"] == 1 and health["total"] == 2


def test_manager_stop_start():
    m = PluginManager()
    m.register(DummyPlugin())
    m.initialize_all(PluginContext())
    m.start_all()
    assert m.stop("dummy") is True
    assert m.get("dummy").state == PluginState.STOPPED
    assert m.stop("dummy") is False          # already stopped
    assert m.start("dummy") is True
    assert m.stop("ghost") is False          # unknown plugin


# ---------- capability registry ----------

def test_capability_register_and_resolve():
    reg = CapabilityRegistry()
    reg.register_plugin(DummyPlugin())
    assert reg.providers("temple:invoke") == ["dummy"]
    assert reg.resolve("temple:invoke") == "dummy"
    assert reg.resolve("payments:capture") is None
    assert reg.count() == 2


def test_capability_resolution_prefers_running():
    reg = CapabilityRegistry()
    m = PluginManager()
    p = DummyPlugin()
    m.register(p)
    reg.register_plugin(p)
    # registered but not running -> not resolvable through the manager
    assert reg.resolve("temple:invoke", m) is None
    m.initialize_all(PluginContext())
    m.start_all()
    assert reg.resolve("temple:invoke", m) == "dummy"


def test_builtin_plugins_all_declare_capabilities():
    for cls in BUILTIN_PLUGINS:
        p = cls()
        assert p.capabilities(), f"{p.name} declares no capabilities"
        assert p.version()


# ---------- event envelope v2 ----------

def test_event_envelope_defaults():
    e = Event(type=EventType.TASK_ROUTED, source="test")
    assert e.correlation_id and e.trace_id
    assert e.actor == "system"
    assert e.tenant == "house-of-ora"
    assert e.signature == ""


def test_event_sign_verify_roundtrip():
    e = Event(type=EventType.DECISION_APPROVED, source="governance",
              payload={"decree": "build school"}).sign(SECRET)
    assert e.signature
    assert e.verify(SECRET) is True
    assert e.verify("wrong-key") is False


def test_event_tamper_detection():
    e = Event(type=EventType.TREASURY_EXECUTED, source="treasury",
              payload={"amount": 100}).sign(SECRET)
    e.payload["amount"] = 1000000  # forgery attempt
    assert e.verify(SECRET) is False


def test_event_causation_chain():
    parent = Event(type=EventType.DECISION_REQUESTED, source="neo")
    child = parent.caused(EventType.DECISION_APPROVED, source="governance")
    assert child.correlation_id == parent.correlation_id
    assert child.causation_id == parent.correlation_id
    assert child.trace_id == parent.trace_id


def test_bus_signs_at_the_gate():
    bus = InMemoryEventBus()
    e = Event(type=EventType.WORKFLOW_STARTED, source="workflows")
    assert e.signature == ""
    bus.publish(e)
    assert e.signature  # sealed by the bus
    record = bus.recent(1)[0]
    assert record["signature"] == e.signature
    assert record["correlation_id"] == e.correlation_id


def test_v1_events_still_constructible():
    """Backwards compatibility: v1-style events (type/source/payload) are valid."""
    e = Event(type="AgentStarted", source="orchestrator", payload={"agent": "kgosi-tau"})
    assert e.type == EventType.AGENT_STARTED


# ---------- platform API ----------

def test_platform_api_lists_plugins(client, neo_headers):
    r = client.get("/api/v1/platform/plugins", headers=neo_headers)
    assert r.status_code == 200
    names = [p["name"] for p in r.json()["plugins"]]
    for expected in ["identity", "events", "orchestrator", "governance",
                     "workflows", "knowledge", "edge", "persistence"]:
        assert expected in names
    states = {p["name"]: p["state"] for p in r.json()["plugins"]}
    assert states["governance"] == "RUNNING"


def test_platform_health(client, neo_headers):
    r = client.get("/api/v1/platform/health", headers=neo_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["running"] == body["total"] >= 8


def test_capability_registry_api(client, neo_headers):
    r = client.get("/api/v1/platform/capabilities", headers=neo_headers)
    assert r.status_code == 200
    caps = [c["capability"] for c in r.json()["capabilities"]]
    assert "governance:seal" in caps and "temple:invoke" in caps


def test_capability_resolve_to_best_beast(client, neo_headers):
    r = client.get("/api/v1/platform/capabilities/veto:generational/resolve",
                   headers=neo_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["plugin"] == "orchestrator"
    assert body["agent"]["agent"] == "elephant"   # the long memory holds the veto


def test_capability_resolve_unknown_404(client, neo_headers):
    r = client.get("/api/v1/platform/capabilities/payments:capture/resolve",
                   headers=neo_headers)
    assert r.status_code == 404


def test_plugin_stop_requires_neo(client, neo_headers, council_headers):
    r = client.post("/api/v1/platform/plugins/edge/stop", headers=council_headers)
    assert r.status_code == 403
    r = client.post("/api/v1/platform/plugins/edge/stop", headers=neo_headers)
    assert r.status_code == 200
    # stopped plugin disappears from capability resolution
    r = client.get("/api/v1/platform/capabilities/edge:dns/resolve", headers=neo_headers)
    assert r.status_code == 404
    # and NEO can bring it back
    r = client.post("/api/v1/platform/plugins/edge/start", headers=neo_headers)
    assert r.status_code == 200
    r = client.get("/api/v1/platform/capabilities/edge:dns/resolve", headers=neo_headers)
    assert r.status_code == 200


def test_platform_requires_auth(client):
    assert client.get("/api/v1/platform/plugins").status_code in (401, 403)
