"""Task Router — capability-matched, least-loaded routing.

Load balancing: among online agents that advertise the capability,
the task goes to the agent with the lowest active/max ratio
(least-busy). Priority is caller-declared; governance tasks from
NEO/COUNCIL callers arrive with priority <= 2 by convention.
"""
import itertools
from datetime import datetime, timezone
from core.logging import get_logger
from events.bus import get_event_bus
from events.types import Event, EventType
from orchestrator.models import Task, TaskStatus
from orchestrator.registry import AgentRegistry, get_registry

log = get_logger("groovcore.router")
_seq = itertools.count(1)


class TaskRouter:
    def __init__(self, registry: AgentRegistry):
        self._registry = registry
        self._tasks: dict[str, Task] = {}

    def submit(self, task: Task) -> Task:
        task.id = f"task-{next(_seq):06d}"
        candidates = self._registry.capable_of(task.capability)
        if not candidates:
            task.status = TaskStatus.REJECTED
            log.info(f"{task.id} REJECTED — no agent for '{task.capability}'")
            self._tasks[task.id] = task
            return task
        chosen = min(candidates, key=lambda a: a.active_tasks / a.max_concurrent_tasks)
        chosen.active_tasks += 1
        task.assigned_agent = chosen.name
        task.status = TaskStatus.ROUTED
        self._tasks[task.id] = task
        get_event_bus().publish(Event(
            type=EventType.TASK_ROUTED, source="orchestrator",
            payload={"task": task.id, "agent": chosen.name,
                     "capability": task.capability, "priority": task.priority}))
        log.info(f"{task.id} -> {chosen.name} [{task.capability}]")
        return task

    def complete(self, task_id: str, result: dict | None = None, ok: bool = True) -> Task:
        task = self._require(task_id)
        agent = self._registry.get(task.assigned_agent)
        agent.active_tasks = max(0, agent.active_tasks - 1)
        if ok:
            agent.completed_tasks += 1
            task.status = TaskStatus.COMPLETED
        else:
            agent.failed_tasks += 1
            task.status = TaskStatus.FAILED
        task.result = result or {}
        task.completed_at = datetime.now(timezone.utc).isoformat()
        return task

    def get(self, task_id: str) -> Task:
        return self._require(task_id)

    def list_tasks(self, status: str | None = None) -> list[Task]:
        tasks = list(self._tasks.values())
        return [t for t in tasks if t.status == status] if status else tasks

    def _require(self, task_id: str) -> Task:
        if task_id not in self._tasks:
            raise KeyError(f"task '{task_id}' unknown")
        return self._tasks[task_id]


_router: TaskRouter | None = None


def get_router() -> TaskRouter:
    global _router
    if _router is None:
        _router = TaskRouter(get_registry())
    return _router


def reset_router() -> None:
    global _router
    _router = None
