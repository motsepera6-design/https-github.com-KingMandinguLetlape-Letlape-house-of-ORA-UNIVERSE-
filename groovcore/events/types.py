"""Canonical Groovcore event types — every module speaks these."""
from enum import StrEnum
from datetime import datetime, timezone
from typing import Any
from pydantic import BaseModel, Field


class EventType(StrEnum):
    AGENT_STARTED = "AgentStarted"
    AGENT_STOPPED = "AgentStopped"
    AGENT_HEALTHY = "AgentHealthy"
    AGENT_UNHEALTHY = "AgentUnhealthy"
    TASK_ROUTED = "TaskRouted"
    DECISION_APPROVED = "DecisionApproved"
    DECISION_VETOED = "DecisionVetoed"
    TREASURY_EXECUTED = "TreasuryExecuted"
    REGISTRY_UPDATED = "RegistryUpdated"
    CONTRACT_DEPLOYED = "ContractDeployed"
    WORKFLOW_STARTED = "WorkflowStarted"
    WORKFLOW_COMPLETED = "WorkflowCompleted"
    WORKFLOW_FAILED = "WorkflowFailed"
    IDENTITY_AUTHENTICATED = "IdentityAuthenticated"
    GOVERNANCE_DIRECTIVE = "GovernanceDirective"


class Event(BaseModel):
    type: EventType
    source: str
    payload: dict[str, Any] = Field(default_factory=dict)
    ts: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
