"""Governance Gateway routes — /governance/*.

Permissions:
- governance:propose -> submit directives (NEO, COUNCIL)
- governance:read    -> inspect decisions, ledger, constitution
"""
from fastapi import APIRouter, Depends, HTTPException
from identity.dependencies import Principal, require
from governance.constitution import CONSTITUTION
from governance.engine import get_engine
from governance.ledger import get_ledger
from governance.models import Directive, GovernanceDecision

router = APIRouter(prefix="/governance", tags=["governance"])


@router.post("/directives", response_model=GovernanceDecision, status_code=201)
def submit_directive(directive: Directive,
                     principal: Principal = Depends(require("governance:propose"))):
    directive.issued_by = directive.issued_by or principal.subject
    return get_engine().command(directive)


@router.get("/decisions", response_model=list[GovernanceDecision])
def list_decisions(status: str | None = None,
                   _: Principal = Depends(require("governance:read"))):
    return get_engine().list_decisions(status)


@router.get("/decisions/{decision_id}", response_model=GovernanceDecision)
def get_decision(decision_id: str, _: Principal = Depends(require("governance:read"))):
    try:
        return get_engine().get(decision_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.get("/constitution")
def read_constitution(_: Principal = Depends(require("governance:read"))):
    return {a.value: c for a, c in CONSTITUTION.items()}


@router.get("/ledger")
def read_ledger(_: Principal = Depends(require("governance:read"))):
    ledger = get_ledger()
    return {"entries": ledger.entries(), "chain_valid": ledger.verify_chain()}
