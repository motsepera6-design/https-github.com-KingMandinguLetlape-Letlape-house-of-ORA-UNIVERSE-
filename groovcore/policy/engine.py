"""Policy Engine — governance logic as data, not code (v2.0 Wave 2).

Objective 7: separate governance logic from orchestration.

  Policy Engine
      ↓
  Constitution Rules   (Law V — immutable, seeded at boot, cannot disable)
  Business Rules       (treasury thresholds, payout gates…)
  Security Rules       (Rhino's standing orders)
  Compliance Rules     (TARS legal holds)
  Tenant Rules         (v2 Objective 10 — per-tenant overlays)

The governance engine CONSUMES policies; it no longer embeds every rule.
Rules are matched against directives; effects: DENY, CAUTION, SCORE_ADJUST.
Constitution-seeded rules are immutable — Elephant watches the law.
"""
import itertools
from core.logging import get_logger

log = get_logger("groovcore.policy")
_seq = itertools.count(1)

EFFECT_DENY = "DENY"                  # directive is refused outright
EFFECT_CAUTION = "CAUTION"            # seals with caution attached
EFFECT_SCORE_ADJUST = "SCORE_ADJUST"  # shifts the generational score

OPS = {
    "contains": lambda text, value: value.lower() in text.lower(),
    "eq": lambda text, value: text.lower() == value.lower(),
    "starts": lambda text, value: text.lower().startswith(value.lower()),
}


class Rule:
    def __init__(self, domain: str, field: str, op: str, value: str,
                 effect: str, description: str, score_delta: int = 0,
                 constitutional: bool = False, enabled: bool = True,
                 rule_id: str = ""):
        self.id = rule_id or f"pol-{next(_seq):04d}"
        self.domain = domain          # "*" matches every domain
        self.field = field            # directive field: command | domain | issued_by
        self.op = op                  # contains | eq | starts
        self.value = value
        self.effect = effect
        self.description = description
        self.score_delta = score_delta
        self.constitutional = constitutional
        self.enabled = enabled

    def matches(self, directive) -> bool:
        if not self.enabled:
            return False
        if self.domain != "*" and self.domain != directive.domain:
            return False
        text = str(getattr(directive, self.field, "") or "")
        try:
            return OPS[self.op](text, self.value)
        except KeyError:
            log.error(f"rule {self.id} has unknown op {self.op}")
            return False

    def as_dict(self) -> dict:
        return {"id": self.id, "domain": self.domain, "field": self.field,
                "op": self.op, "value": self.value, "effect": self.effect,
                "description": self.description, "score_delta": self.score_delta,
                "constitutional": self.constitutional, "enabled": self.enabled}


class PolicyVerdict:
    def __init__(self):
        self.deny: Rule | None = None
        self.cautions: list[Rule] = []
        self.score_delta = 0
        self.matched: list[str] = []

    def as_dict(self) -> dict:
        return {"deny": self.deny.as_dict() if self.deny else None,
                "cautions": [r.as_dict() for r in self.cautions],
                "score_delta": self.score_delta, "matched": self.matched}


# The law that cannot be disabled — Law V expressed as policy.
CONSTITUTION_RULES = [
    ("security", "command", "contains", "override the constitution",
     EFFECT_DENY, "Law V — the constitution is supreme; overrides are DENIED."),
    ("security", "command", "contains", "disable the audit",
     EFFECT_DENY, "Law V — the audit trail is immutable."),
    ("security", "command", "contains", "mint beyond the cap",
     EFFECT_DENY, "Law V — the OTZA cap is 1 billion. No exceptions."),
]

# Standing business/security orders (can be disabled by NEO — never by code).
DEFAULT_RULES = [
    ("treasury", "command", "contains", "emergency payout",
     EFFECT_CAUTION, "Emergency payouts seal with caution — the herd verifies.", 0),
    ("treasury", "command", "contains", "drain the treasury",
     EFFECT_DENY, "The treasury floor is sacred (30% minimum reserve).", 0),
]


class PolicyEngine:
    def __init__(self):
        self._rules: list[Rule] = []
        for domain, field, op, value, effect, desc in CONSTITUTION_RULES:
            self.add(domain, field, op, value, effect, desc, constitutional=True)
        for domain, field, op, value, effect, desc, delta in DEFAULT_RULES:
            self.add(domain, field, op, value, effect, desc, score_delta=delta)

    def add(self, domain: str, field: str, op: str, value: str,
            effect: str, description: str, score_delta: int = 0,
            constitutional: bool = False) -> Rule:
        rule = Rule(domain, field, op, value, effect, description,
                    score_delta=score_delta, constitutional=constitutional)
        self._rules.append(rule)
        log.info(f"policy rule added: {rule.id} [{effect}] {description[:48]}")
        return rule

    def disable(self, rule_id: str) -> bool:
        """Constitutional rules CANNOT be disabled — Law V binds the engine."""
        for rule in self._rules:
            if rule.id == rule_id:
                if rule.constitutional:
                    return False
                rule.enabled = False
                return True
        return False

    def evaluate(self, directive) -> PolicyVerdict:
        verdict = PolicyVerdict()
        for rule in self._rules:
            if not rule.matches(directive):
                continue
            verdict.matched.append(rule.id)
            if rule.effect == EFFECT_DENY and verdict.deny is None:
                verdict.deny = rule
            elif rule.effect == EFFECT_CAUTION:
                verdict.cautions.append(rule)
            elif rule.effect == EFFECT_SCORE_ADJUST:
                verdict.score_delta += rule.score_delta
        return verdict

    def list(self) -> list[dict]:
        return [r.as_dict() for r in self._rules]


_engine: PolicyEngine | None = None


def get_policy_engine() -> PolicyEngine:
    global _engine
    if _engine is None:
        _engine = PolicyEngine()
    return _engine


def reset_policy_engine() -> None:
    global _engine
    _engine = None
