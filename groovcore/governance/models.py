"""Governance domain models — the decision pipeline."""
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field


class GenerationalImpact(StrEnum):
    BLESSES = "BLESSES"        # helps future generations
    NEUTRAL = "NEUTRAL"        # no material generational effect
    MORTGAGES = "MORTGAGES"    # costs future generations


class Verdict(StrEnum):
    ALLOWED = "ALLOWED"
    CAUTIONED = "CAUTIONED"
    VETOED = "VETOED"


class DecisionStatus(StrEnum):
    DENIED = "DENIED"                  # constitutional assault — Law V
    BLOCKED_BY_VETO = "BLOCKED_BY_VETO"  # Elephant veto — Law II
    SEALED = "SEALED"                  # decree sealed by Kgosi Tau — Law IV
    CAUTION_SEALED = "CAUTION_SEALED"  # sealed with caution attached


class Directive(BaseModel):
    """A sovereign directive entering the governance gateway."""
    domain: str                       # e.g. "treasury", "land", "security"
    command: str                      # what is being ordered
    irreversible: bool = False
    impact: GenerationalImpact = GenerationalImpact.NEUTRAL
    issued_by: str = "NEO"
    metadata: dict[str, Any] = Field(default_factory=dict)


class ElephantCounsel(BaseModel):
    """The long memory's judgment on a directive."""
    generational_score: int           # 0-100 across 3-7 generations
    verdict: Verdict
    precedent: str = ""
    speech: str = ""


class GovernanceDecision(BaseModel):
    id: str = ""
    directive: Directive
    status: DecisionStatus
    counsel: ElephantCounsel | None = None
    decree: str = ""                  # sealed decree text (when sealed)
    reason: str = ""
    audit_hash: str = ""              # sha256 of the decision record
    anchored: bool = False            # blockchain anchor written
    anchor_ref: str = ""
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat())
