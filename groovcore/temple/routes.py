"""Temple API — invoke rites across the bridge.

  POST /temple/invoke            -> request an invocation (COUNCIL+)
  GET  /temple/invocations/{id}  -> status of an invocation
  POST /temple/complete          -> the Temple runtime calls home (AGENT)
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from identity.dependencies import Principal, require
from temple.bridge import get_temple_bridge

router = APIRouter(prefix="/temple", tags=["temple"])


class InvokeRequest(BaseModel):
    rite: str                       # e.g. "flame:memory", "emissary:dispatch"
    payload: dict = Field(default_factory=dict)


class CompleteRequest(BaseModel):
    correlation_id: str
    result: dict = Field(default_factory=dict)
    error: str = ""


@router.post("/invoke", status_code=202)
def invoke(req: InvokeRequest, principal: Principal = Depends(require("temple:invoke"))):
    inv = get_temple_bridge().invoke(
        req.rite, req.payload, actor=getattr(principal, "username", "system"))
    return inv.as_dict()


@router.get("/invocations/{invocation_id}")
def status(invocation_id: str, _: Principal = Depends(require("temple:read"))):
    inv = get_temple_bridge().get(invocation_id)
    if not inv:
        raise HTTPException(404, f"no invocation {invocation_id}")
    return inv.as_dict()


@router.post("/complete")
def complete(req: CompleteRequest, _: Principal = Depends(require("temple:complete"))):
    payload = {**req.result, **({"error": req.error} if req.error else {})}
    inv = get_temple_bridge().complete(req.correlation_id, payload)
    if not inv:
        raise HTTPException(404, "unknown correlation_id")
    return inv.as_dict()
