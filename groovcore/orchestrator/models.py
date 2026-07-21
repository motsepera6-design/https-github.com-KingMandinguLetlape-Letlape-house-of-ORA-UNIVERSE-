"""Agent Orchestrator domain models.

Every intelligence in the ORA Universe registers here as an Agent:
Kgosi Tau, Elephant, Rhino, Buffalo, Cheetah, Kamara — and future models.
"""
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field


class AgentKind(StrEnum):
    SOVEREIGN = "sovereign"      # Kgosi Tau — decree authority
    MEMORY = "memory"            # Elephant — generational wisdom & veto
    SECURITY = "security"        # Rhino — enforcement & recovery
    OPERATIONS = "operations"    # Buffalo — collective momentum
    SPEED = "speed"              # Cheetah — precision strikes
    RUNTIME = "runtime"          # Kamara — temple runtime & emissaries
    EXTERNAL = "external"        # future models


class AgentState(StrEnum):
    REGISTERED = "registered"
    STARTING = "starting"
    ONLINE = "online"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    RETIRED = "retired"


class AgentManifest(BaseModel):
    name: str
    kind: AgentKind
    version: str = "1.0.0"
    endpoint: str = ""           # where the agent actually lives (http/module)
    capabilities: list[str] = Field(default_factory=list)
    max_concurrent_tasks: int = 10
    description: str = ""


class AgentRecord(AgentManifest):
    state: AgentState = AgentState.REGISTERED
    active_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    last_heartbeat: str = ""
    registered_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat())


class TaskStatus(StrEnum):
    QUEUED = "queued"
    ROUTED = "routed"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"        # no capable agent available


class Task(BaseModel):
    id: str = ""
    capability: str              # e.g. "governance:decree", "memory:veto-check"
    payload: dict[str, Any] = Field(default_factory=dict)
    priority: int = 5            # 1 highest — 10 lowest
    status: TaskStatus = TaskStatus.QUEUED
    assigned_agent: str = ""
    result: dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: str = ""
