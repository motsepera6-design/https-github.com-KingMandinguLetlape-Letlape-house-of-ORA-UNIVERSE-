"""Built-in plugins — the v1 modules, adapted to the platform lifecycle.

Nothing was rewritten. Each existing subsystem is WRAPPED, not touched:
graft, never overwrite. External products (Temple OS, Ndlovu Pay,
Alutha ARC, analytics) plug in the same way via entry points.
"""
from kernel.plugin import GroovcorePlugin, PluginContext


class _ModulePlugin(GroovcorePlugin):
    """Base for thin wrappers around existing singletons."""
    name = "module"
    kind = "core"
    _caps: list[str] = []

    def capabilities(self) -> list[str]:
        return list(self._caps)

    def version(self) -> str:
        return "1.0.0"


class IdentityPlugin(_ModulePlugin):
    name = "identity"
    _caps = ["identity:authenticate", "identity:authorize", "identity:issue-token"]


class EventsPlugin(_ModulePlugin):
    name = "events"
    _caps = ["events:publish", "events:subscribe", "events:replay"]


class OrchestratorPlugin(_ModulePlugin):
    name = "orchestrator"
    kind = "agent"
    _caps = ["agents:route", "agents:task", "agents:heartbeat",
             "governance:decree", "governance:command", "constitution:guard",
             "memory:recall", "veto:generational", "counsel:weigh-future",
             "precedent:lookup", "security:enforce", "hellwatch:scan",
             "ops:execute", "herd:coordinate", "scout:recon",
             "strike:fast-task", "escalate:handoff", "temple:invoke",
             "emissary:dispatch", "ora:registry", "flame:memory"]

    def health(self):
        from orchestrator.registry import get_registry
        agents = get_registry().list_agents()
        h = super().health()
        h["agents_online"] = len(agents)
        return h


class GovernancePlugin(_ModulePlugin):
    name = "governance"
    _caps = ["governance:seal", "governance:veto", "governance:audit",
             "constitution:enforce", "ledger:anchor"]

    def health(self):
        from governance.ledger import get_ledger
        h = super().health()
        h["chain_valid"] = get_ledger().verify_chain()
        return h


class WorkflowsPlugin(_ModulePlugin):
    name = "workflows"
    kind = "workflow"
    _caps = ["workflows:run", "workflows:approve", "workflows:compensate",
             "treasury:execute"]

    def health(self):
        from workflows.engine import get_workflow_engine
        h = super().health()
        h["definitions"] = len(get_workflow_engine().list_definitions())
        return h


class KnowledgePlugin(_ModulePlugin):
    name = "knowledge"
    kind = "knowledge"
    _caps = ["knowledge:recall", "knowledge:index", "knowledge:remember"]

    def health(self):
        from knowledge.store import get_store
        h = super().health()
        h["memories"] = get_store().count()
        return h


class EdgePlugin(_ModulePlugin):
    name = "edge"
    _caps = ["edge:dns", "edge:zones"]


class PersistencePlugin(_ModulePlugin):
    name = "persistence"
    _caps = ["persistence:ledger", "persistence:knowledge"]

    def health(self):
        from db.client import get_db
        db = get_db()
        h = super().health()
        h["postgres"] = "connected" if db.connected else (
            "disabled" if not db.enabled else "unreachable")
        return h


class TemplePlugin(_ModulePlugin):
    """Kamara Temple OS bridge — an independent runtime across the bus."""
    name = "temple"
    kind = "temple"
    _caps = ["temple:invoke", "temple:complete", "flame:memory",
             "emissary:dispatch", "ora:registry"]

    def health(self):
        from temple.bridge import get_temple_bridge
        h = super().health()
        h["pending_invocations"] = get_temple_bridge().pending()
        return h


class PolicyPlugin(_ModulePlugin):
    """Policy Engine — governance logic as data."""
    name = "policy"
    _caps = ["policies:read", "policies:write", "policies:evaluate"]

    def health(self):
        from policy.engine import get_policy_engine
        h = super().health()
        rules = get_policy_engine().list()
        h["rules"] = len(rules)
        h["constitutional_rules"] = sum(1 for r in rules if r["constitutional"])
        return h


BUILTIN_PLUGINS = [
    IdentityPlugin, EventsPlugin, OrchestratorPlugin, GovernancePlugin,
    WorkflowsPlugin, KnowledgePlugin, EdgePlugin, PersistencePlugin,
    TemplePlugin, PolicyPlugin,
]
