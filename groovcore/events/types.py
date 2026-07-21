"""Canonical Groovcore event types — every module speaks these.

v2 envelope: every event carries correlation/causation/trace ids, actor,
tenant, and an HMAC-SHA256 signature. All fields default safely — v1
events constructed without them remain valid (backwards compatible).
"""
import hashlib
import hmac
import json
import uuid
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
    DECISION_REQUESTED = "DecisionRequested"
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
    KNOWLEDGE_INDEXED = "KnowledgeIndexed"
    KNOWLEDGE_RETRIEVED = "KnowledgeRetrieved"
    TEMPLE_INVOCATION_REQUESTED = "TempleInvocationRequested"
    TEMPLE_INVOCATION_COMPLETED = "TempleInvocationCompleted"
    AUDIT_COMMITTED = "AuditCommitted"


def _new_id() -> str:
    return uuid.uuid4().hex[:16]


class Event(BaseModel):
    type: EventType
    source: str
    payload: dict[str, Any] = Field(default_factory=dict)
    ts: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    # ---- v2 envelope (all optional, all backwards compatible) --------
    correlation_id: str = Field(default_factory=_new_id)  # one request's whole journey
    causation_id: str = ""        # id of the event that caused this one
    trace_id: str = Field(default_factory=_new_id)        # distributed trace
    actor: str = "system"         # who acted (principal id / agent name)
    tenant: str = "house-of-ora"  # multi-tenancy ready (v2 Objective 10)
    signature: str = ""           # HMAC-SHA256 — set by sign()

    # ---- signing ------------------------------------------------------
    def signing_payload(self) -> bytes:
        body = {
            "type": self.type.value, "source": self.source,
            "payload": self.payload, "ts": self.ts,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id, "trace_id": self.trace_id,
            "actor": self.actor, "tenant": self.tenant,
        }
        return json.dumps(body, sort_keys=True).encode()

    def sign(self, secret: str) -> "Event":
        self.signature = hmac.new(
            secret.encode(), self.signing_payload(), hashlib.sha256).hexdigest()
        return self

    def verify(self, secret: str) -> bool:
        if not self.signature:
            return False
        expected = hmac.new(
            secret.encode(), self.signing_payload(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, self.signature)

    def caused(self, event_type: EventType, source: str,
               payload: dict[str, Any] | None = None, actor: str = "") -> "Event":
        """Child event — inherits correlation/trace, points causation at self."""
        return Event(
            type=event_type, source=source, payload=payload or {},
            correlation_id=self.correlation_id, causation_id=self.correlation_id,
            trace_id=self.trace_id, actor=actor or self.actor, tenant=self.tenant)
