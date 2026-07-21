"""Workflow Engine — DAG execution with approvals and compensation.

Doctrine:
- TASK steps        -> Agent Orchestrator (capability routing)
- GOVERNANCE steps  -> Governance Gateway (constitution + Elephant veto BIND)
- APPROVAL steps    -> run pauses until a principal with the approver role approves
- COMPENSATION steps -> on failure, run in reverse for completed steps
A vetoed/denied governance step FAILS the workflow — the law holds everywhere.
"""
import itertools
from datetime import datetime, timezone
from core.logging import get_logger
from events.bus import get_event_bus
from events.types import Event, EventType
from governance.engine import get_engine as get_governance
from governance.models import DecisionStatus, Directive
from orchestrator.router import get_router
from orchestrator.models import Task, TaskStatus
from workflows.models import (
    RunStatus, StepDefinition, StepRun, StepStatus, StepType,
    WorkflowDefinition, WorkflowRun,
)

log = get_logger("groovcore.workflows")
_seq = itertools.count(1)


class WorkflowEngine:
    def __init__(self):
        self._definitions: dict[str, WorkflowDefinition] = {}
        self._runs: dict[str, WorkflowRun] = {}

    # ---- definitions -------------------------------------------------
    def register(self, definition: WorkflowDefinition) -> WorkflowDefinition:
        names = [s.name for s in definition.steps]
        if len(names) != len(set(names)):
            raise ValueError("step names must be unique")
        compensations = {s.name: s for s in definition.steps
                         if s.type == StepType.COMPENSATION}
        for comp in compensations.values():
            if comp.compensates not in names:
                raise ValueError(
                    f"compensation '{comp.name}' targets unknown step '{comp.compensates}'")
            target = next(s for s in definition.steps if s.name == comp.compensates)
            if target.type == StepType.COMPENSATION:
                raise ValueError("compensation cannot target a compensation")
        self._definitions[definition.name] = definition
        log.info(f"workflow registered: {definition.name} ({len(definition.steps)} steps)")
        return definition

    def get_definition(self, name: str) -> WorkflowDefinition:
        if name not in self._definitions:
            raise KeyError(f"workflow '{name}' not registered")
        return self._definitions[name]

    def list_definitions(self) -> list[WorkflowDefinition]:
        return list(self._definitions.values())

    # ---- runs ---------------------------------------------------------
    def start(self, workflow_name: str) -> WorkflowRun:
        definition = self.get_definition(workflow_name)
        run = WorkflowRun(
            id=f"run-{next(_seq):06d}", workflow=workflow_name,
            step_runs=[StepRun(name=s.name) for s in definition.steps])
        self._runs[run.id] = run
        get_event_bus().publish(Event(
            type=EventType.WORKFLOW_STARTED, source="workflows",
            payload={"run": run.id, "workflow": workflow_name}))
        return self._execute(run, definition)

    def approve(self, run_id: str, approver_role: str) -> WorkflowRun:
        run = self._require_run(run_id)
        if run.status != RunStatus.AWAITING_APPROVAL:
            raise ValueError(f"run {run_id} is not awaiting approval")
        definition = self.get_definition(run.workflow)
        pending = next(s for s in run.step_runs
                       if s.status == StepStatus.AWAITING_APPROVAL)
        step_def = next(s for s in definition.steps if s.name == pending.name)
        if approver_role != step_def.approver_role and approver_role != "NEO":
            raise PermissionError(
                f"step requires {step_def.approver_role} approval, got {approver_role}")
        pending.status = StepStatus.COMPLETED
        pending.output = {"approved_by": approver_role}
        pending.completed_at = _now()
        run.status = RunStatus.RUNNING
        return self._execute(run, definition, resume_after=pending.name)

    def get_run(self, run_id: str) -> WorkflowRun:
        return self._require_run(run_id)

    def list_runs(self, status: str | None = None) -> list[WorkflowRun]:
        runs = list(self._runs.values())
        return [r for r in runs if r.status == status] if status else runs

    # ---- execution core -------------------------------------------------
    def _execute(self, run: WorkflowRun, definition: WorkflowDefinition,
                 resume_after: str | None = None) -> WorkflowRun:
        skipping = resume_after is not None
        for step_def, step_run in zip(definition.steps, run.step_runs):
            if skipping:
                if step_def.name == resume_after:
                    skipping = False
                continue
            if step_run.status in (StepStatus.COMPLETED, StepStatus.SKIPPED):
                continue
            if step_def.type == StepType.COMPENSATION:
                step_run.status = StepStatus.SKIPPED  # only runs on failure
                continue
            outcome = self._run_step(step_def, step_run)
            if outcome == "await":
                run.status = RunStatus.AWAITING_APPROVAL
                return run
            if outcome == "fail":
                return self._fail(run, definition, step_run)
        run.status = RunStatus.COMPLETED
        run.completed_at = _now()
        get_event_bus().publish(Event(
            type=EventType.WORKFLOW_COMPLETED, source="workflows",
            payload={"run": run.id, "workflow": run.workflow}))
        return run

    def _run_step(self, step_def: StepDefinition, step_run: StepRun) -> str:
        step_run.status = StepStatus.RUNNING
        try:
            if step_def.type == StepType.APPROVAL:
                step_run.status = StepStatus.AWAITING_APPROVAL
                return "await"
            if step_def.type == StepType.GOVERNANCE:
                decision = get_governance().command(Directive(
                    domain=step_def.domain, command=step_def.command,
                    irreversible=step_def.irreversible))
                step_run.output = {"decision": decision.id, "status": decision.status.value}
                if decision.status in (DecisionStatus.DENIED, DecisionStatus.BLOCKED_BY_VETO):
                    step_run.status = StepStatus.FAILED
                    step_run.completed_at = _now()
                    return "fail"
            else:  # TASK
                task = get_router().submit(Task(
                    capability=step_def.capability, payload=step_def.payload))
                step_run.output = {"task": task.id, "agent": task.assigned_agent,
                                   "status": task.status.value}
                if task.status == TaskStatus.REJECTED:
                    step_run.status = StepStatus.FAILED
                    step_run.completed_at = _now()
                    return "fail"
            step_run.status = StepStatus.COMPLETED
            step_run.completed_at = _now()
            return "ok"
        except Exception as exc:  # noqa: BLE001
            step_run.status = StepStatus.FAILED
            step_run.output = {"error": str(exc)}
            step_run.completed_at = _now()
            return "fail"

    def _fail(self, run: WorkflowRun, definition: WorkflowDefinition,
              failed_step: StepRun) -> WorkflowRun:
        run.error = f"step '{failed_step.name}' failed"
        compensations = {s.compensates: s for s in definition.steps
                         if s.type == StepType.COMPENSATION}
        compensated_ok = True
        compensated_any = False
        # reverse-order compensation of completed steps
        for step_run in reversed(run.step_runs):
            if step_run.status != StepStatus.COMPLETED:
                continue
            comp_def = compensations.get(step_run.name)
            if not comp_def:
                continue
            comp_run = next(s for s in run.step_runs if s.name == comp_def.name)
            comp_run.status = StepStatus.RUNNING
            if comp_def.type == StepType.COMPENSATION and comp_def.capability:
                task = get_router().submit(Task(
                    capability=comp_def.capability,
                    payload={**comp_def.payload, "undo_of": step_run.name}))
                comp_run.output = {"task": task.id, "agent": task.assigned_agent}
                if task.status == TaskStatus.REJECTED:
                    compensated_ok = False
            comp_run.status = StepStatus.COMPENSATED
            comp_run.completed_at = _now()
            step_run.status = StepStatus.COMPENSATED
            compensated_any = True
        run.status = RunStatus.COMPENSATED if (compensated_ok and compensated_any) \
            else RunStatus.FAILED
        run.completed_at = _now()
        get_event_bus().publish(Event(
            type=EventType.WORKFLOW_FAILED, source="workflows",
            payload={"run": run.id, "workflow": run.workflow,
                     "error": run.error, "compensated": compensated_ok}))
        return run

    def _require_run(self, run_id: str) -> WorkflowRun:
        if run_id not in self._runs:
            raise KeyError(f"run '{run_id}' unknown")
        return self._runs[run_id]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


_engine: WorkflowEngine | None = None


def get_workflow_engine() -> WorkflowEngine:
    global _engine
    if _engine is None:
        _engine = WorkflowEngine()
    return _engine


def reset_workflow_engine() -> None:
    global _engine
    _engine = None
