"""Platform API — inspect and command the plugin runtime.

  GET /platform/plugins                    -> every plugin, state, capabilities
  GET /platform/plugins/{name}/health      -> one plugin's heartbeat
  GET /platform/health                     -> whole-platform health
  GET /platform/capabilities               -> the capability registry
  GET /platform/capabilities/{cap}/resolve -> best plugin + best agent
  POST /platform/plugins/{name}/start|stop -> lifecycle control (NEO)
"""
from fastapi import APIRouter, Depends, HTTPException
from core.logging import get_logger
from identity.dependencies import Principal, require
from kernel.manager import get_plugin_manager
from kernel.capabilities import get_capability_registry
from kernel.plugin import PluginState
from orchestrator.registry import get_registry

log = get_logger("groovcore.kernel.api")
router = APIRouter(prefix="/platform", tags=["platform"])


@router.get("/plugins")
def list_plugins(_: Principal = Depends(require("platform:read"))):
    return {"plugins": get_plugin_manager().list()}


@router.get("/health")
def platform_health(_: Principal = Depends(require("platform:read"))):
    return get_plugin_manager().health_all()


@router.get("/plugins/{name}/health")
def plugin_health(name: str, _: Principal = Depends(require("platform:read"))):
    plugin = get_plugin_manager().get(name)
    if not plugin:
        raise HTTPException(404, f"no plugin named {name}")
    report = plugin.health()
    report["capabilities"] = plugin.capabilities()
    report["version"] = plugin.version()
    return report


@router.post("/plugins/{name}/start")
def start_plugin(name: str, _: Principal = Depends(require("platform:admin"))):
    if not get_plugin_manager().get(name):
        raise HTTPException(404, f"no plugin named {name}")
    if not get_plugin_manager().start(name):
        raise HTTPException(409, f"plugin {name} could not start")
    return {"name": name, "state": PluginState.RUNNING.value}


@router.post("/plugins/{name}/stop")
def stop_plugin(name: str, _: Principal = Depends(require("platform:admin"))):
    if not get_plugin_manager().get(name):
        raise HTTPException(404, f"no plugin named {name}")
    if not get_plugin_manager().stop(name):
        raise HTTPException(409, f"plugin {name} is not running")
    return {"name": name, "state": PluginState.STOPPED.value}


@router.get("/capabilities")
def list_capabilities(_: Principal = Depends(require("platform:read"))):
    registry = get_capability_registry()
    return {"count": registry.count(), "capabilities": registry.list()}


@router.get("/capabilities/{capability}/resolve")
def resolve_capability(capability: str,
                       _: Principal = Depends(require("platform:read"))):
    """Task → Capability Registry → Best Plugin → Best Agent."""
    manager = get_plugin_manager()
    plugin_name = get_capability_registry().resolve(capability, manager)
    if not plugin_name:
        raise HTTPException(404, f"no RUNNING plugin provides '{capability}'")
    # best agent: least-loaded online agent holding the capability
    agents = get_registry().capable_of(capability)
    best = None
    if agents:
        best_record = min(agents, key=lambda a: a.active_tasks / a.max_concurrent_tasks)
        best = {"agent": best_record.name, "kind": best_record.kind.value,
                "load": f"{best_record.active_tasks}/{best_record.max_concurrent_tasks}"}
    return {"capability": capability, "plugin": plugin_name, "agent": best}
