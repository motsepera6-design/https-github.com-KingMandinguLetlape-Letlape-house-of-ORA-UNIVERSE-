"""Policy API — inspect the law, write new law (NEO only), never unwrite.

  GET  /policies                  -> every rule, constitutional and standing
  POST /policies                  -> NEO adds a rule
  POST /policies/{id}/disable     -> NEO disables a standing rule
                                    (constitutional rules REFUSE — Law V)
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from identity.dependencies import Principal, require
from policy.engine import (EFFECT_CAUTION, EFFECT_DENY, EFFECT_SCORE_ADJUST,
                           get_policy_engine)

router = APIRouter(prefix="/policies", tags=["policies"])
_EFFECTS = {EFFECT_DENY, EFFECT_CAUTION, EFFECT_SCORE_ADJUST}


class RuleRequest(BaseModel):
    domain: str = "*"
    field: str = "command"
    op: str = "contains"
    value: str
    effect: str
    description: str
    score_delta: int = 0


@router.get("")
def list_policies(_: Principal = Depends(require("policies:read"))):
    rules = get_policy_engine().list()
    return {"count": len(rules), "rules": rules}


@router.post("", status_code=201)
def add_policy(req: RuleRequest, _: Principal = Depends(require("platform:admin"))):
    if req.effect not in _EFFECTS:
        raise HTTPException(422, f"effect must be one of {sorted(_EFFECTS)}")
    rule = get_policy_engine().add(
        req.domain, req.field, req.op, req.value, req.effect,
        req.description, score_delta=req.score_delta)
    return rule.as_dict()


@router.post("/{rule_id}/disable")
def disable_policy(rule_id: str, _: Principal = Depends(require("platform:admin"))):
    engine = get_policy_engine()
    if not any(r["id"] == rule_id for r in engine.list()):
        raise HTTPException(404, f"no rule {rule_id}")
    if not engine.disable(rule_id):
        raise HTTPException(
            409, f"rule {rule_id} is constitutional — Law V cannot be disabled")
    return {"id": rule_id, "enabled": False}
