"""Workflow Engine domain models — DAG definitions and runs."""
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field


class StepType(StrEnum):
    TASK = "task"                # routed through the Agent Orchestrator
    GOVERNANCE = "governance"    # judged by the Governance Gateway
    APPROVAL = "approval"        # human/sovereign approval gate
    COMPENSATION = "compensation"  # undo step — runs on downstream failure


class StepStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    AWAITING_APPROVAL = "awaiting_approval"
    COMPENSATED = "compensated"


class StepDefinition(BaseModel):
    name: str
    type: StepType
    # TASK
    capability: str = ""
    payload: dict[str, Any] = Field(default_factory=dict)
    # GOVERNANCE
    domain: str = ""
    command: str = ""
    irreversible: bool = False
    # APPROVAL
    approver_role: str = "NEO"
    # COMPENSATION
    compensates: str = ""        # name of the step this undoes


class WorkflowDefinition(BaseModel):
    name: str
    description: str = ""
    steps: list[StepDefinition]
    version: str = "1.0.0"


class StepRun(BaseModel):
    name: str
    status: StepStatus = StepStatus.PENDING
    output: dict[str, Any] = Field(default_factory=dict)
    completed_at: str = ""


class RunStatus(StrEnum):
    RUNNING = "running"
    AWAITING_APPROVAL = "awaiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    COMPENSATED = "compensated"  # failed, but undo steps ran clean


class WorkflowRun(BaseModel):
    id: str = ""
    workflow: str
    status: RunStatus = RunStatus.RUNNING
    step_runs: list[StepRun] = Field(default_factory=list)
    error: str = ""
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: str = ""
