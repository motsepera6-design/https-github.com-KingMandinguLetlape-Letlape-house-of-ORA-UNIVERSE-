import pytest
from orchestrator.registry import get_registry
from orchestrator.court import COURT
from workflows.engine import WorkflowEngine
from workflows.models import (
    RunStatus, StepDefinition, StepStatus, StepType, WorkflowDefinition,
)
from workflows.treasury import INVOICE_TO_TREASURY, LAND_TRANSFER


@pytest.fixture()
def engine():
    return WorkflowEngine()


def test_register_rejects_duplicate_step_names(engine):
    with pytest.raises(ValueError):
        engine.register(WorkflowDefinition(name="bad", steps=[
            StepDefinition(name="a", type=StepType.TASK, capability="ops:execute"),
            StepDefinition(name="a", type=StepType.TASK, capability="ops:execute"),
        ]))


def test_register_rejects_orphan_compensation(engine):
    with pytest.raises(ValueError):
        engine.register(WorkflowDefinition(name="bad2", steps=[
            StepDefinition(name="undo", type=StepType.COMPENSATION,
                           compensates="ghost", capability="ops:execute"),
        ]))


def test_canonical_workflows_valid(engine):
    for wf in (INVOICE_TO_TREASURY, LAND_TRANSFER):
        engine.register(wf)
    assert len(engine.list_definitions()) == 2


# ---- execution (needs the court online — boot it like main.py does) ----
@pytest.fixture()
def court():
    registry = get_registry()
    for m in COURT:
        if m.name not in [a.name for a in registry.list_agents()]:
            registry.register(m)
            registry.start(m.name)
    return registry


def test_invoice_workflow_parks_at_approval(engine, court):
    engine.register(INVOICE_TO_TREASURY)
    run = engine.start("invoice-to-treasury")
    assert run.status == RunStatus.AWAITING_APPROVAL
    steps = {s.name: s for s in run.step_runs}
    assert steps["intake"].status == StepStatus.COMPLETED
    assert steps["royal-decree"].status == StepStatus.COMPLETED
    assert steps["sovereign-approval"].status == StepStatus.AWAITING_APPROVAL
    assert steps["treasury-execution"].status == StepStatus.PENDING


def test_approval_completes_invoice_workflow(engine, court):
    engine.register(INVOICE_TO_TREASURY)
    run = engine.start("invoice-to-treasury")
    run = engine.approve(run.id, "NEO")
    assert run.status == RunStatus.COMPLETED
    steps = {s.name: s for s in run.step_runs}
    assert steps["treasury-execution"].status == StepStatus.COMPLETED
    assert steps["archive"].status == StepStatus.COMPLETED
    assert steps["undo-treasury"].status == StepStatus.SKIPPED  # no failure


def test_wrong_role_cannot_approve(engine, court):
    engine.register(INVOICE_TO_TREASURY)
    run = engine.start("invoice-to-treasury")
    with pytest.raises(PermissionError):
        engine.approve(run.id, "AGENT")


def test_veto_fails_workflow_and_compensates(engine, court):
    wf = WorkflowDefinition(
        name="land-grab",
        steps=[
            StepDefinition(name="recon", type=StepType.TASK,
                           capability="scout:recon"),
            StepDefinition(name="law", type=StepType.GOVERNANCE,
                           domain="land", irreversible=True,
                           command="sell ancestral land to a foreign syndicate"),
            StepDefinition(name="undo-recon", type=StepType.COMPENSATION,
                           compensates="recon", capability="scout:recon"),
        ])
    engine.register(wf)
    run = engine.start("land-grab")
    assert run.status in (RunStatus.COMPENSATED, RunStatus.FAILED)
    steps = {s.name: s for s in run.step_runs}
    assert steps["law"].status == StepStatus.FAILED       # Elephant veto BINDS
    assert steps["recon"].status == StepStatus.COMPENSATED
    assert steps["undo-recon"].status == StepStatus.COMPENSATED
    assert "sell ancestral land" in run.error or "law" in run.error


def test_rejected_task_fails_workflow(engine, court):
    wf = WorkflowDefinition(
        name="impossible",
        steps=[StepDefinition(name="magic", type=StepType.TASK,
                              capability="magic:impossible")])
    engine.register(wf)
    run = engine.start("impossible")
    assert run.status == RunStatus.FAILED


# ---- API-level ------------------------------------------------------------
def test_workflows_listed(client, auth_headers):
    r = client.get("/api/v1/workflows", headers=auth_headers)
    assert r.status_code == 200
    names = {w["name"] for w in r.json()}
    assert "invoice-to-treasury" in names


def test_full_workflow_via_api(client, auth_headers):
    r = client.post("/api/v1/workflows/invoice-to-treasury/runs", headers=auth_headers)
    assert r.status_code == 201
    run = r.json()
    assert run["status"] == "awaiting_approval"
    r = client.post(f"/api/v1/workflows/runs/{run['id']}/approve", headers=auth_headers)
    assert r.status_code == 200
    assert r.json()["status"] == "completed"


def test_workflows_require_auth(client):
    assert client.get("/api/v1/workflows").status_code == 401
