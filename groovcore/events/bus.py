"""Event Bus — Redis Streams in production, in-memory in dev.

Doctrine: modules communicate through events only. Never tight coupling.
v2: the bus seals every event with the realm's HMAC key at the gate.
"""
from abc import ABC, abstractmethod
from collections import defaultdict
from typing import Callable
from core.logging import get_logger
from events.types import Event

log = get_logger("groovcore.events")
Handler = Callable[[Event], None]


def _sign_if_needed(event: Event) -> Event:
    """The bus seals every event with the realm's key — unsigned events
    get signed at the gate; pre-signed events pass untouched."""
    if not event.signature:
        from core.config import get_settings
        event.sign(get_settings().jwt_secret)
    return event


class EventBus(ABC):
    @abstractmethod
    def publish(self, event: Event) -> str: ...
    @abstractmethod
    def subscribe(self, event_type: str, handler: Handler) -> None: ...
    @abstractmethod
    def recent(self, count: int = 50) -> list[dict]: ...


class InMemoryEventBus(EventBus):
    """Dev/test bus — synchronous dispatch, ring-buffer history."""

    def __init__(self, history: int = 1000):
        self._handlers: dict[str, list[Handler]] = defaultdict(list)
        self._history: list[dict] = []
        self._cap = history
        self._seq = 0

    def publish(self, event: Event) -> str:
        _sign_if_needed(event)
        self._seq += 1
        record = {"id": str(self._seq), **event.model_dump()}
        self._history.append(record)
        if len(self._history) > self._cap:
            self._history = self._history[-self._cap:]
        for handler in self._handlers.get(event.type, []) + self._handlers.get("*", []):
            try:
                handler(event)
            except Exception as exc:  # noqa: BLE001
                log.error(f"event handler failed for {event.type}: {exc}")
        log.info(f"event {event.type} from {event.source}")
        return record["id"]

    def subscribe(self, event_type: str, handler: Handler) -> None:
        self._handlers[event_type].append(handler)

    def recent(self, count: int = 50) -> list[dict]:
        return self._history[-count:]


class RedisStreamsBus(EventBus):
    """Production bus — Redis Streams (XADD/XREVRANGE). Handlers run via poll()."""

    STREAM = "groovcore:events"

    def __init__(self, redis_url: str):
        import redis
        self._r = redis.Redis.from_url(redis_url, decode_responses=True)
        self._r.ping()
        self._handlers: dict[str, list[Handler]] = defaultdict(list)
        log.info("redis streams event bus active")

    def publish(self, event: Event) -> str:
        _sign_if_needed(event)
        return self._r.xadd(self.STREAM, {"data": event.model_dump_json()})

    def subscribe(self, event_type: str, handler: Handler) -> None:
        self._handlers[event_type].append(handler)

    def poll(self, last_id: str = "$", block_ms: int = 1000) -> str:
        """Blocking read — dispatch to subscribed handlers. Returns last seen id."""
        resp = self._r.xread({self.STREAM: last_id}, count=100, block=block_ms)
        if not resp:
            return last_id
        for _, entries in resp:
            for entry_id, fields in entries:
                event = Event.model_validate_json(fields["data"])
                for handler in self._handlers.get(event.type, []) + self._handlers.get("*", []):
                    try:
                        handler(event)
                    except Exception as exc:  # noqa: BLE001
                        log.error(f"event handler failed for {event.type}: {exc}")
                last_id = entry_id
        return last_id

    def recent(self, count: int = 50) -> list[dict]:
        out = []
        for entry_id, fields in self._r.xrevrange(self.STREAM, count=count):
            out.append({"id": entry_id, **Event.model_validate_json(fields["data"]).model_dump()})
        return out


_bus: EventBus | None = None


def get_event_bus() -> EventBus:
    global _bus
    if _bus is None:
        from core.config import get_settings
        url = get_settings().redis_url
        if url:
            try:
                _bus = RedisStreamsBus(url)
            except Exception as exc:  # noqa: BLE001
                log.error(f"redis unavailable ({exc}) — falling back to in-memory bus")
                _bus = InMemoryEventBus()
        else:
            _bus = InMemoryEventBus()
    return _bus


def reset_event_bus() -> None:
    """Test hook."""
    global _bus
    _bus = None
