"""Temple Bridge — Kamara Temple OS as an independent runtime (v2.0 Wave 2).

Doctrine (Objective 4): Temple is NOT embedded in Groovcore. It lives
across the event bus:

  Groovcore ──TempleInvocationRequested──▶ Redis Streams ──▶ Temple Runtime
  Groovcore ◀─TempleInvocationCompleted── Redis Streams ◀── Temple Runtime

Correlation is carried by the signed v2 envelope (correlation_id).
In dev the in-memory bus links both sides; in prod both connect to the
same Redis stream. Loose coupling wins.
"""
import itertools
from datetime import datetime, timezone
from core.logging import get_logger
from events.bus import get_event_bus
from events.types import Event, EventType

log = get_logger("groovcore.temple")
_seq = itertools.count(1)


class Invocation:
    def __init__(self, invocation_id: str, rite: str, payload: dict,
                 actor: str, correlation_id: str):
        self.id = invocation_id
        self.rite = rite
        self.payload = payload
        self.actor = actor
        self.correlation_id = correlation_id
        self.status = "AWAITING_TEMPLE"     # AWAITING_TEMPLE | COMPLETED | FAILED
        self.result: dict = {}
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.completed_at = ""

    def as_dict(self) -> dict:
        return {k: getattr(self, k) for k in
                ("id", "rite", "payload", "actor", "correlation_id",
                 "status", "result", "created_at", "completed_at")}


class TempleBridge:
    """Groovcore's side of the temple bridge."""

    def __init__(self):
        self._invocations: dict[str, Invocation] = {}
        self._by_correlation: dict[str, str] = {}
        get_event_bus().subscribe(
            EventType.TEMPLE_INVOCATION_COMPLETED.value, self._on_completed)

    def invoke(self, rite: str, payload: dict, actor: str = "system") -> Invocation:
        inv = Invocation(f"inv-{next(_seq):06d}", rite, payload, actor, "")
        event = Event(
            type=EventType.TEMPLE_INVOCATION_REQUESTED, source="groovcore.temple",
            payload={"invocation_id": inv.id, "rite": rite, **payload},
            actor=actor)
        inv.correlation_id = event.correlation_id
        self._invocations[inv.id] = inv
        self._by_correlation[event.correlation_id] = inv.id
        get_event_bus().publish(event)      # signed at the gate
        log.info(f"temple invocation requested: {inv.id} rite={rite} "
                 f"corr={event.correlation_id}")
        return inv

    def _on_completed(self, event: Event) -> None:
        self.complete(event.correlation_id, dict(event.payload))

    def complete(self, correlation_id: str, payload: dict) -> Invocation | None:
        inv_id = self._by_correlation.get(correlation_id)
        if not inv_id:
            log.warning(f"temple completion for unknown correlation {correlation_id}")
            return None
        inv = self._invocations[inv_id]
        inv.status = "FAILED" if payload.get("error") else "COMPLETED"
        inv.result = payload
        inv.completed_at = datetime.now(timezone.utc).isoformat()
        log.info(f"temple invocation {inv.id} -> {inv.status}")
        return inv

    def get(self, invocation_id: str) -> Invocation | None:
        return self._invocations.get(invocation_id)

    def pending(self) -> int:
        return sum(1 for i in self._invocations.values()
                   if i.status == "AWAITING_TEMPLE")


_bridge: TempleBridge | None = None


def get_temple_bridge() -> TempleBridge:
    global _bridge
    if _bridge is None:
        _bridge = TempleBridge()
    return _bridge


def reset_temple_bridge() -> None:
    global _bridge
    _bridge = None
