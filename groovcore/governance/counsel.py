"""Elephant Counsel — generational weighing, mirroring elephant-ai doctrine.

Elephant Law II: nothing irreversible happens without Elephant counsel.
Veto rule (from alutha-alpha/elephant-ai):
    MORTGAGES + irreversible  -> VETOED
    generational score < 40   -> VETOED
    score < 70 or MORTGAGES   -> CAUTIONED
    else                      -> ALLOWED
"""
from governance.models import Directive, ElephantCounsel, GenerationalImpact, Verdict

MEMORY_SPEECH_ANSWER = "This path was walked before. Here is what it cost."
MEMORY_SPEECH_TO_SOVEREIGN = "The children will inherit this."

# What the long memory has already seen cost the herd
COSTLY_PRECEDENTS = {
    "sell ancestral land": "1899 — the land never came back. Score: 0.",
    "sell mineral rights": "The reefs were sold once. Only the holes remain.",
    "mortgage the herd": "Debt taken in one season is paid for seven.",
    "sell land": "Land sold is a grandmother buried twice.",
    "debt": "The lender becomes the chief.",
    "privatize water": "Water is the first ancestor. It is not for sale.",
}

# Signals that a command mortgages future generations
MORTGAGE_SIGNALS = (
    "sell", "mortgage", "lease forever", "perpetual", "irrevocable",
    "debt", "liquidate", "strip", "privatize", "export the reserve",
)

# Signals of blessing
BLESSING_SIGNALS = (
    "plant", "build school", "clinic", "restore", "regenerate",
    "endow", "apprentice", "teach", "seed", "grazing",
)


def infer_impact(directive: Directive) -> GenerationalImpact:
    """If the issuer did not declare impact, the long memory infers it."""
    if directive.impact != GenerationalImpact.NEUTRAL:
        return directive.impact
    lower = directive.command.lower()
    if any(s in lower for s in MORTGAGE_SIGNALS):
        return GenerationalImpact.MORTGAGES
    if any(s in lower for s in BLESSING_SIGNALS):
        return GenerationalImpact.BLESSES
    return GenerationalImpact.NEUTRAL


def weigh_future(directive: Directive) -> int:
    """Generational score 0-100 — the FutureHerd tusk's weighing."""
    score = 70  # neutral baseline
    impact = infer_impact(directive)
    if impact == GenerationalImpact.BLESSES:
        score += 25
    elif impact == GenerationalImpact.MORTGAGES:
        score -= 45
    if directive.irreversible:
        score -= 20 if impact != GenerationalImpact.BLESSES else 0
    lower = directive.command.lower()
    if any(p in lower for p in COSTLY_PRECEDENTS):
        score -= 25  # the pattern was seen before, and it cost
    return max(0, min(100, score))


def find_precedent(directive: Directive) -> str:
    lower = directive.command.lower()
    for pattern, cost in COSTLY_PRECEDENTS.items():
        if pattern in lower:
            return cost
    return ""


def consult(directive: Directive) -> ElephantCounsel:
    """What does the long memory say?"""
    impact = infer_impact(directive)
    score = weigh_future(directive)
    precedent = find_precedent(directive)

    if impact == GenerationalImpact.MORTGAGES and directive.irreversible:
        verdict = Verdict.VETOED
    elif score < 40:
        verdict = Verdict.VETOED
    elif score < 70 or impact == GenerationalImpact.MORTGAGES:
        verdict = Verdict.CAUTIONED
    else:
        verdict = Verdict.ALLOWED

    speech = MEMORY_SPEECH_ANSWER if precedent else MEMORY_SPEECH_TO_SOVEREIGN
    return ElephantCounsel(
        generational_score=score, verdict=verdict,
        precedent=precedent, speech=speech)
