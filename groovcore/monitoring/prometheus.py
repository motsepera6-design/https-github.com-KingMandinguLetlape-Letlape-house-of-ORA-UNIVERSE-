"""Prometheus text-format metrics — Grafana-ready.

Scrapes counters from the live modules: events, agents, governance,
workflows. No external deps — the exposition format is plain text.
"""
from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from events.bus import get_event_bus
from orchestrator.registry import get_registry
from governance.engine import get_engine as get_governance
from workflows.engine import get_workflow_engine

router = APIRouter(tags=["observability"])


@router.get("/metrics/prometheus", response_class=PlainTextResponse)
def prometheus():
    lines = []

    def metric(name, help_text, mtype, samples):
        lines.append(f"# HELP {name} {help_text}")
        lines.append(f"# TYPE {name} {mtype}")
        for labels, value in samples:
            lines.append(f"{name}{labels} {value}")

    bus = get_event_bus()
    events = bus.recent(100000)
    by_type: dict[str, int] = {}
    for e in events:
        by_type[e["type"]] = by_type.get(e["type"], 0) + 1
    metric("groovcore_events_total", "Canonical events published", "counter",
           [(f'{{type="{t}"}}', c) for t, c in sorted(by_type.items())])

    registry = get_registry()
    metric("groovcore_agents", "Registered agents by state", "gauge",
           [(f'{{agent="{a.name}",state="{a.state.value}"}}', 1)
            for a in registry.list_agents()])
    metric("groovcore_agent_tasks_completed", "Tasks completed per agent", "counter",
           [(f'{{agent="{a.name}"}}', a.completed_tasks) for a in registry.list_agents()])

    gov = get_governance()
    by_status: dict[str, int] = {}
    for d in gov.list_decisions():
        by_status[d.status.value] = by_status.get(d.status.value, 0) + 1
    metric("groovcore_governance_decisions_total", "Governance decisions by status", "counter",
           [(f'{{status="{s}"}}', c) for s, c in sorted(by_status.items())])

    wf = get_workflow_engine()
    by_run: dict[str, int] = {}
    for r in wf.list_runs():
        by_run[r.status.value] = by_run.get(r.status.value, 0) + 1
    metric("groovcore_workflow_runs_total", "Workflow runs by status", "counter",
           [(f'{{status="{s}"}}', c) for s, c in sorted(by_run.items())])

    return "\n".join(lines) + "\n"
