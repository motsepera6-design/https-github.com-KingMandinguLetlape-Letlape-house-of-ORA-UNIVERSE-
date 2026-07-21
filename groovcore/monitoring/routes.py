"""Observability — health, metrics, event audit trail."""
import time
from fastapi import APIRouter, Depends
from identity.dependencies import Principal, require
from events.bus import get_event_bus

router = APIRouter(tags=["monitoring"])
_started = time.time()


@router.get("/health")
def health():
    return {
        "status": "online",
        "system": "GROOVCORE v1.0 — Sovereign Operating Core",
        "uptime_seconds": round(time.time() - _started, 2),
        "event_bus": type(get_event_bus()).__name__,
    }


@router.get("/metrics")
def metrics(_: Principal = Depends(require("metrics:read"))):
    """Prometheus/Grafana-compatible counters (expands with modules)."""
    bus = get_event_bus()
    return {
        "events_published": len(bus.recent(10000)),
        "uptime_seconds": round(time.time() - _started, 2),
    }


@router.get("/audit/events")
def audit_events(count: int = 50, _: Principal = Depends(require("events:read"))):
    return get_event_bus().recent(min(count, 200))
