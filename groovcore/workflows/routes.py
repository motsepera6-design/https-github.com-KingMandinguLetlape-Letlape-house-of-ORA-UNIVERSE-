"""Workflow Engine routes — /workflows/*."""
from fastapi import APIRouter, Depends, HTTPException, status
from identity.dependencies import Principal, require
from workflows.engine import get_workflow_engine
from workflows.models import WorkflowDefinition, WorkflowRun

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("", response_model=list[WorkflowDefinition])
def list_workflows(_: Principal = Depends(require("workflows:read"))):
    return get_workflow_engine().list_definitions()


@router.post("", response_model=WorkflowDefinition, status_code=201)
def register_workflow(definition: WorkflowDefinition,
                      _: Principal = Depends(require("workflows:manage"))):
    try:
        return get_workflow_engine().register(definition)
    except ValueError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc)) from exc


@router.get("/{name}", response_model=WorkflowDefinition)
def get_workflow(name: str, _: Principal = Depends(require("workflows:read"))):
    try:
        return get_workflow_engine().get_definition(name)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/{name}/runs", response_model=WorkflowRun, status_code=201)
def start_run(name: str, _: Principal = Depends(require("workflows:run"))):
    try:
        return get_workflow_engine().start(name)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.get("/runs/all", response_model=list[WorkflowRun])
def list_runs(status: str | None = None, _: Principal = Depends(require("workflows:read"))):
    return get_workflow_engine().list_runs(status)


@router.get("/runs/{run_id}", response_model=WorkflowRun)
def get_run(run_id: str, _: Principal = Depends(require("workflows:read"))):
    try:
        return get_workflow_engine().get_run(run_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/runs/{run_id}/approve", response_model=WorkflowRun)
def approve_run(run_id: str, principal: Principal = Depends(require("workflows:approve"))):
    try:
        return get_workflow_engine().approve(run_id, principal.role.value)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
