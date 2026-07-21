import pytest
from orchestrator.models import AgentManifest, AgentKind, Task, TaskStatus
from orchestrator.registry import AgentRegistry
from orchestrator.router import TaskRouter
from orchestrator.court import COURT


@pytest.fixture()
def registry():
    return AgentRegistry()


@pytest.fixture()
def router(registry):
    return TaskRouter(registry)


def test_register_and_discover(registry):
    registry.register(AgentManifest(
        name="test-beast", kind=AgentKind.SPEED,
        capabilities=["strike:fast-task"]))
    assert registry.get("test-beast").kind == AgentKind.SPEED
    assert len(registry.list_agents()) == 1


def test_duplicate_registration_rejected(registry):
    m = AgentManifest(name="dup", kind=AgentKind.SPEED)
    registry.register(m)
    with pytest.raises(ValueError):
        registry.register(m)


def test_court_has_six_agents():
    names = {m.name for m in COURT}
    assert names == {"kgosi-tau", "elephant", "rhino", "buffalo", "cheetah", "kamara"}


def test_kgosi_tau_holds_decree_capability():
    kt = next(m for m in COURT if m.name == "kgosi-tau")
    assert "governance:decree" in kt.capabilities


def test_elephant_holds_veto_capability():
    el = next(m for m in COURT if m.name == "elephant")
    assert "veto:generational" in el.capabilities


def test_offline_agent_receives_no_tasks(registry, router):
    registry.register(AgentManifest(
        name="sleepy", kind=AgentKind.MEMORY, capabilities=["memory:recall"]))
    task = router.submit(Task(capability="memory:recall"))
    assert task.status == TaskStatus.REJECTED


def test_task_routes_to_capable_online_agent(registry, router):
    registry.register(AgentManifest(
        name="el-1", kind=AgentKind.MEMORY, capabilities=["veto:generational"]))
    registry.start("el-1")
    task = router.submit(Task(capability="veto:generational",
                              payload={"command": "sell mineral rights"}))
    assert task.status == TaskStatus.ROUTED
    assert task.assigned_agent == "el-1"


def test_least_busy_load_balancing(registry, router):
    for name in ("b-1", "b-2"):
        registry.register(AgentManifest(
            name=name, kind=AgentKind.OPERATIONS,
            capabilities=["ops:execute"], max_concurrent_tasks=2))
        registry.start(name)
    t1 = router.submit(Task(capability="ops:execute"))
    t2 = router.submit(Task(capability="ops:execute"))
    assert t1.assigned_agent != t2.assigned_agent  # spread across both


def test_capacity_exhaustion_rejects(registry, router):
    registry.register(AgentManifest(
        name="tiny", kind=AgentKind.SPEED,
        capabilities=["strike:fast-task"], max_concurrent_tasks=1))
    registry.start("tiny")
    assert router.submit(Task(capability="strike:fast-task")).status == TaskStatus.ROUTED
    assert router.submit(Task(capability="strike:fast-task")).status == TaskStatus.REJECTED


def test_complete_frees_capacity(registry, router):
    registry.register(AgentManifest(
        name="tiny2", kind=AgentKind.SPEED,
        capabilities=["strike:fast-task"], max_concurrent_tasks=1))
    registry.start("tiny2")
    t1 = router.submit(Task(capability="strike:fast-task"))
    router.complete(t1.id, result={"done": True})
    t2 = router.submit(Task(capability="strike:fast-task"))
    assert t2.status == TaskStatus.ROUTED
    assert registry.get("tiny2").completed_tasks == 1


def test_unhealthy_heartbeat_degrades(registry):
    registry.register(AgentManifest(name="sick", kind=AgentKind.SECURITY,
                                    capabilities=["security:enforce"]))
    registry.start("sick")
    rec = registry.heartbeat("sick", healthy=False)
    assert rec.state.value == "degraded"


# ---- API-level --------------------------------------------------------
def test_agents_api_lists_court(client, auth_headers):
    r = client.get("/api/v1/agents", headers=auth_headers)
    assert r.status_code == 200
    names = {a["name"] for a in r.json()}
    assert {"kgosi-tau", "elephant", "rhino", "buffalo", "cheetah", "kamara"} <= names


def test_court_agents_boot_online(client, auth_headers):
    r = client.get("/api/v1/agents/kgosi-tau", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["state"] == "online"


def test_agents_api_requires_auth(client):
    assert client.get("/api/v1/agents").status_code == 401


def test_agent_api_key_can_submit_task(client):
    r = client.post("/api/v1/tasks",
                    headers={"X-API-Key": "test-agent-key-123"},
                    json={"capability": "veto:generational",
                          "payload": {"command": "sell the ancestral land"},
                          "priority": 1})
    assert r.status_code == 201
    assert r.json()["assigned_agent"] == "elephant"
    assert r.json()["status"] == "routed"


def test_unknown_capability_rejected(client, auth_headers):
    r = client.post("/api/v1/tasks", headers=auth_headers,
                    json={"capability": "magic:impossible"})
    assert r.status_code == 201
    assert r.json()["status"] == "rejected"


def test_register_agent_requires_manage_permission(client):
    r = client.post("/api/v1/agents",
                    headers={"X-API-Key": "test-agent-key-123"},
                    json={"name": "rogue", "kind": "external"})
    assert r.status_code == 403  # AGENT role cannot manage the court
