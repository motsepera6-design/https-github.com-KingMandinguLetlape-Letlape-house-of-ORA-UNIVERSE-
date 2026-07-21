"""Agent Orchestrator routes — /agents /tasks.

Permissions:
- agents:read   -> discover & inspect
- agents:manage -> register / start / stop / heartbeat (NEO only by default)
- agents:task   -> submit tasks
- tasks:manage  -> complete tasks (the assigned agent or NEO)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from identity.dependencies import Principal, require
from orchestrator.models import AgentManifest, AgentRecord, Task
from orchestrator.registry import get_registry
from orchestrator.router import get_router

router = APIRouter(tags=["orchestrator"])


# ---- agents ---------------------------------------------------------
@router.get("/agents", response_model=list[AgentRecord])
def list_agents(kind: str | None = None, _: Principal = Depends(require("agents:read"))):
    return get_registry().list_agents(kind)


@router.get("/agents/{name}", response_model=AgentRecord)
def get_agent(name: str, _: Principal = Depends(require("agents:read"))):
    try:
        return get_registry().get(name)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/agents", response_model=AgentRecord, status_code=201)
def register_agent(manifest: AgentManifest, _: Principal = Depends(require("agents:manage"))):
    try:
        return get_registry().register(manifest)
    except ValueError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc


@router.post("/agents/{name}/start", response_model=AgentRecord)
def start_agent(name: str, _: Principal = Depends(require("agents:manage"))):
    try:
        return get_registry().start(name)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/agents/{name}/stop", response_model=AgentRecord)
def stop_agent(name: str, _: Principal = Depends(require("agents:manage"))):
    try:
        return get_registry().stop(name)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/agents/{name}/heartbeat", response_model=AgentRecord)
def heartbeat(name: str, healthy: bool = True, _: Principal = Depends(require("agents:manage"))):
    try:
        return get_registry().heartbeat(name, healthy)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


# ---- tasks -----------------------------------------------------------
@router.get("/tasks", response_model=list[Task])
def list_tasks(status: str | None = None, _: Principal = Depends(require("agents:read"))):
    return get_router().list_tasks(status)


@router.post("/tasks", response_model=Task, status_code=201)
def submit_task(task: Task, _: Principal = Depends(require("agents:task"))):
    return get_router().submit(task)


@router.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: str, _: Principal = Depends(require("agents:read"))):
    try:
        return get_router().get(task_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/tasks/{task_id}/complete", response_model=Task)
def complete_task(task_id: str, result: dict | None = None, ok: bool = True,
                  _: Principal = Depends(require("agents:manage"))):
    try:
        return get_router().complete(task_id, result, ok)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
