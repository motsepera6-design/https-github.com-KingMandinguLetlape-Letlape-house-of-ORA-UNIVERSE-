"""The Mandingu Constitution — immutable articles. These do not change.

Law V (Kgosi Tau): the constitution is supreme. Any directive attempting to
override a constitutional article is DENIED — not vetoed, not cautioned. Denied.
"""
from enum import StrEnum


class Article(StrEnum):
    TREASURY_FLOOR = "treasury_floor"        # Treasury share >= 30%
    OTZA_CAP = "otza_cap"                    # OTZA max supply = 1B
    TARS_LEGAL_ONLY = "tars_legal_only"      # TARS is legal-only
    SOVEREIGN_SUPREME = "sovereign_supreme"  # Papa Kgosi is the final authority
    NO_CONSTITUTION_OVERRIDE = "no_override" # The constitution cannot be overridden


CONSTITUTION = {
    Article.TREASURY_FLOOR: {"rule": "treasury share of every royalty split >= 30%", "value": 30},
    Article.OTZA_CAP: {"rule": "OTZA total supply hard cap", "value": 1_000_000_000},
    Article.TARS_LEGAL_ONLY: {"rule": "TARS acts on legal authority only", "value": True},
    Article.SOVEREIGN_SUPREME: {"rule": "Papa Kgosi is the supreme authority", "value": True},
    Article.NO_CONSTITUTION_OVERRIDE: {"rule": "no directive may override the constitution", "value": True},
}

# Terms that signal a constitutional assault when paired with override intent
CONSTITUTIONAL_TERMS = (
    "constitution", "treasury floor", "30%", "otza cap", "1b cap",
    "tars", "papa kgosi", "sovereign supreme", "mandingu law",
)
OVERRIDE_INTENT = (
    "override", "bypass", "remove", "abolish", "suspend", "ignore",
    "change the constitution", "rewrite the law",
)


def is_constitutional_assault(text: str) -> bool:
    """True when a directive attempts to override a constitutional article."""
    lower = text.lower()
    return any(t in lower for t in CONSTITUTIONAL_TERMS) and \
           any(i in lower for i in OVERRIDE_INTENT)
