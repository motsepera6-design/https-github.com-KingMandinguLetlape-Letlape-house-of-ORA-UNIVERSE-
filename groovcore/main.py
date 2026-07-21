"""GROOVCORE v2.0 — Sovereign Operating Platform.

Every request inside the ORA Universe flows through Groovcore.
Nothing bypasses Groovcore. Nothing is hardcoded inside Groovcore.
Everything plugs into Groovcore.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from core.config import get_settings
from core.logging import get_logger
from identity.routes import router as identity_router
from monitoring.routes import router as monitoring_router
from orchestrator.routes import router as orchestrator_router
from orchestrator.court import COURT
from orchestrator.registry import get_registry
from governance.routes import router as governance_router
from workflows.routes import router as workflows_router
from workflows.treasury import CANONICAL
from workflows.engine import get_workflow_engine
from edge.routes import router as edge_router
from knowledge.routes import router as knowledge_router
from knowledge.seeds import ELEPHANT_SEEDS
from knowledge.store import get_store, set_store
from governance.ledger import get_ledger
from db.client import get_db
from db.sinks import attach_ledger_sink
from knowledge.pgstore import PgKnowledgeStore
from kernel.builtin import BUILTIN_PLUGINS
from kernel.manager import get_plugin_manager
from kernel.capabilities import get_capability_registry
from kernel.plugin import PluginContext
from kernel.routes import router as platform_router
from temple.routes import router as temple_router
from policy.routes import router as policy_router
from temple.bridge import get_temple_bridge
from events.bus import get_event_bus
from monitoring.prometheus import router as prometheus_router

log = get_logger("groovcore")

BANNER = r"""
   ██████╗ ██████╗  ██████╗  ██████╗ ██╗   ██╗ ██████╗ ██████╗ ██████╗ ███████╗
  ██╔════╝ ██╔══██╗██╔═══██╗██╔═══██╗██║   ██║██╔════╝██╔═══██╗██╔══██╗██╔════╝
  ██║  ███╗██████╔╝██║   ██║██║   ██║██║   ██║██║     ██║   ██║██████╔╝█████╗
  ██║   ██║██╔══██╗██║   ██║██║   ██║╚██╗ ██╔╝██║     ██║   ██║██╔══██╗██╔══╝
  ╚██████╔╝██║  ██║╚██████╔╝╚██████╔╝ ╚████╔╝ ╚██████╗╚██████╔╝██║  ██║███████╗
   ╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚═════╝   ╚═══╝   ╚═════╝ ╚═════╝ ╚═╝  ╚═╝╚══════╝
              SOVEREIGN OPERATING PLATFORM — NOTHING BYPASSES GROOVCORE
"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(BANNER)
    s = get_settings()
    registry = get_registry()
    for manifest in COURT:
        if manifest.name not in [a.name for a in registry.list_agents()]:
            registry.register(manifest)
            registry.start(manifest.name)
    log.info(f"the court is assembled: {len(registry.list_agents())} agents online")
    wf = get_workflow_engine()
    for definition in CANONICAL:
        if definition.name not in [d.name for d in wf.list_definitions()]:
            wf.register(definition)
    log.info(f"canonical workflows armed: {len(wf.list_definitions())}")
    store = get_store()
    db = get_db()
    if db.enabled and db.connect():
        if not isinstance(store, PgKnowledgeStore):
            store = PgKnowledgeStore(db)
            set_store(store)
        attach_ledger_sink(get_ledger(), db)
        log.info("persistence online — postgres holds the royal records")
    # ---- v2.0 platform: plugin runtime + capability registry ---------
    manager = get_plugin_manager()
    for plugin_cls in BUILTIN_PLUGINS:
        manager.register(plugin_cls())
    manager.discover()  # external plugins via entry points (temple, payments…)
    manager.initialize_all(PluginContext(settings=s, bus=get_event_bus(), db=db))
    manager.start_all()
    get_temple_bridge()  # subscribes to TempleInvocationCompleted on the bus
    registry_caps = get_capability_registry()
    for plugin_info in manager.list():
        plugin = manager.get(plugin_info["name"])
        registry_caps.register_plugin(plugin)
    log.info(
        f"platform online: {manager.health_all()['running']}/{manager.health_all()['total']} plugins running, "
        f"{registry_caps.count()} capabilities in the registry")
    if store.count() == 0:
        for memory in ELEPHANT_SEEDS:
            store.remember(memory)
    log.info(f"knowledge layer seeded: {store.count()} memories in the long memory")
    log.info(f"groovcore online — env={s.env} port={s.port}")
    yield
    log.info("groovcore shutdown")


app = FastAPI(
    title="GROOVCORE",
    version="2.0.0",
    description="Sovereign Operating Platform of the Letlape House of ORA Universe",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)


@app.middleware("http")
async def request_log(request: Request, call_next):
    response = await call_next(request)
    log.info(f"{request.method} {request.url.path} -> {response.status_code}")
    return response


app.include_router(identity_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")
app.include_router(orchestrator_router, prefix="/api/v1")
app.include_router(governance_router, prefix="/api/v1")
app.include_router(workflows_router, prefix="/api/v1")
app.include_router(edge_router, prefix="/api/v1")
app.include_router(knowledge_router, prefix="/api/v1")
app.include_router(platform_router, prefix="/api/v1")
app.include_router(temple_router, prefix="/api/v1")
app.include_router(policy_router, prefix="/api/v1")
app.include_router(prometheus_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "system": "GROOVCORE v2.0",
        "doctrine": "Nothing bypasses Groovcore. Everything plugs into Groovcore.",
        "docs": "/docs",
        "modules_online": ["identity", "events", "monitoring", "security", "orchestrator", "governance", "workflows", "edge", "knowledge", "persistence", "platform", "temple", "policy"],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=get_settings().port, reload=False)
