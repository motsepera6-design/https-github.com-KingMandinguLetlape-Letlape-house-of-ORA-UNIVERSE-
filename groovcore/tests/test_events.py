from events.bus import InMemoryEventBus
from events.types import Event, EventType


def test_publish_and_history():
    bus = InMemoryEventBus()
    bus.publish(Event(type=EventType.AGENT_STARTED, source="test", payload={"agent": "kgosi-tau"}))
    bus.publish(Event(type=EventType.DECISION_APPROVED, source="test"))
    history = bus.recent()
    assert len(history) == 2
    assert history[0]["type"] == EventType.AGENT_STARTED


def test_subscribe_receives_events():
    bus = InMemoryEventBus()
    received = []
    bus.subscribe(EventType.DECISION_VETOED, received.append)
    bus.publish(Event(type=EventType.DECISION_VETOED, source="elephant",
                      payload={"reason": "mortgages future generations"}))
    assert len(received) == 1
    assert received[0].payload["reason"].startswith("mortgages")


def test_wildcard_subscriber():
    bus = InMemoryEventBus()
    received = []
    bus.subscribe("*", received.append)
    for t in (EventType.AGENT_STARTED, EventType.TREASURY_EXECUTED, EventType.WORKFLOW_COMPLETED):
        bus.publish(Event(type=t, source="test"))
    assert len(received) == 3


def test_audit_endpoint_requires_permission(client, auth_headers):
    assert client.get("/api/v1/audit/events").status_code == 401
    r = client.get("/api/v1/audit/events", headers=auth_headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
