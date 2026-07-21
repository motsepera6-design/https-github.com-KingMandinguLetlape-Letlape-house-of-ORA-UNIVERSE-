"""Agent Registry — registration, discovery, heartbeat, lifecycle.

Doctrine: an agent may only receive tasks when ONLINE and within its
concurrency limit. State transitions emit canonical events.
"""
from datetime import datetime, timezone
from core.logging import get_logger
from events.bus import get_event_bus
from events.types import Event, EventType
from orchestrator.models import AgentManifest, AgentRecord, AgentState

log = get_logger("groovcore.orchestrator")


class AgentRegistry:
    def __init__(self):
        self._agents: dict[str, AgentRecord] = {}

    # ---- lifecycle -------------------------------------------------
    def register(self, manifest: AgentManifest) -> AgentRecord:
        if manifest.name in self._agents:
            raise ValueError(f"agent '{manifest.name}' already registered")
        record = AgentRecord(**manifest.model_dump())
        self._agents[manifest.name] = record
        log.info(f"agent registered: {manifest.name} ({manifest.kind})")
        return record

    def start(self, name: str) -> AgentRecord:
        rec = self._require(name)
        rec.state = AgentState.ONLINE
        rec.last_heartbeat = _now()
        get_event_bus().publish(Event(
            type=EventType.AGENT_STARTED, source="orchestrator",
            payload={"agent": name, "kind": rec.kind.value}))
        return rec

    def stop(self, name: str) -> AgentRecord:
        rec = self._require(name)
        rec.state = AgentState.OFFLINE
        get_event_bus().publish(Event(
            type=EventType.AGENT_STOPPED, source="orchestrator",
            payload={"agent": name}))
        return rec

    def retire(self, name: str) -> AgentRecord:
        rec = self._require(name)
        rec.state = AgentState.RETIRED
        return rec

    # ---- health ----------------------------------------------------
    def heartbeat(self, name: str, healthy: bool = True) -> AgentRecord:
        rec = self._require(name)
        rec.last_heartbeat = _now()
        if healthy and rec.state in (AgentState.DEGRADED, AgentState.REGISTERED):
            rec.state = AgentState.ONLINE
            get_event_bus().publish(Event(
                type=EventType.AGENT_HEALTHY, source="orchestrator",
                payload={"agent": name}))
        elif not healthy and rec.state == AgentState.ONLINE:
            rec.state = AgentState.DEGRADED
            get_event_bus().publish(Event(
                type=EventType.AGENT_UNHEALTHY, source="orchestrator",
                payload={"agent": name}))
        return rec

    # ---- discovery ---------------------------------------------------
    def get(self, name: str) -> AgentRecord:
        return self._require(name)

    def list_agents(self, kind: str | None = None) -> list[AgentRecord]:
        agents = list(self._agents.values())
        return [a for a in agents if a.kind == kind] if kind else agents

    def capable_of(self, capability: str) -> list[AgentRecord]:
        """Online agents advertising this capability, with capacity."""
        return [
            a for a in self._agents.values()
            if capability in a.capabilities
            and a.state == AgentState.ONLINE
            and a.active_tasks < a.max_concurrent_tasks
        ]

    def _require(self, name: str) -> AgentRecord:
        if name not in self._agents:
            raise KeyError(f"agent '{name}' not registered")
        return self._agents[name]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


_registry: AgentRegistry | None = None


def get_registry() -> AgentRegistry:
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
    return _registry


def reset_registry() -> None:
    global _registry
    _registry = None
