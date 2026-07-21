"""Plugin Manager — dynamic discovery, one lifecycle, platform health.

Discovery sources (in order):
  1. Built-in plugins (kernel.builtin — the v1 modules, adapted)
  2. Python entry points in group `groovcore.plugins` (external packages)
A plugin that fails to start is marked FAILED — it never takes the
platform down with it.
"""
import importlib.metadata
from core.logging import get_logger
from kernel.plugin import GroovcorePlugin, PluginContext, PluginState

log = get_logger("groovcore.kernel")

ENTRY_POINT_GROUP = "groovcore.plugins"


class PluginManager:
    def __init__(self):
        self._plugins: dict[str, GroovcorePlugin] = {}

    # ---- registration & discovery -----------------------------------
    def register(self, plugin: GroovcorePlugin) -> None:
        if plugin.name in self._plugins:
            return
        self._plugins[plugin.name] = plugin
        log.info(f"plugin registered: {plugin.name} ({plugin.kind} v{plugin.version()})")

    def discover(self) -> int:
        """Load external plugins via entry points. Returns count loaded."""
        loaded = 0
        try:
            eps = importlib.metadata.entry_points(group=ENTRY_POINT_GROUP)
        except TypeError:  # older python API
            eps = importlib.metadata.entry_points().get(ENTRY_POINT_GROUP, [])
        for ep in eps:
            try:
                cls = ep.load()
                self.register(cls())
                loaded += 1
            except Exception as exc:  # noqa: BLE001
                log.error(f"plugin entry point {ep.name} failed to load: {exc}")
        if loaded:
            log.info(f"discovered {loaded} external plugin(s)")
        return loaded

    # ---- lifecycle ---------------------------------------------------
    def initialize_all(self, ctx: PluginContext) -> None:
        for plugin in self._plugins.values():
            if plugin.state != PluginState.REGISTERED:
                continue
            try:
                plugin.initialize(ctx)
            except Exception as exc:  # noqa: BLE001
                plugin.fail(exc)
                log.error(f"plugin {plugin.name} initialize failed: {exc}")

    def start_all(self) -> None:
        for plugin in self._plugins.values():
            if plugin.state not in (PluginState.INITIALIZED, PluginState.STOPPED):
                continue
            try:
                plugin.start()
            except Exception as exc:  # noqa: BLE001
                plugin.fail(exc)
                log.error(f"plugin {plugin.name} start failed: {exc}")

    def start(self, name: str) -> bool:
        p = self._plugins.get(name)
        if not p or p.state == PluginState.RUNNING:
            return False
        p.start()
        return p.state == PluginState.RUNNING

    def stop(self, name: str) -> bool:
        p = self._plugins.get(name)
        if not p or p.state != PluginState.RUNNING:
            return False
        p.stop()
        return p.state == PluginState.STOPPED

    # ---- introspection -----------------------------------------------
    def get(self, name: str) -> GroovcorePlugin | None:
        return self._plugins.get(name)

    def list(self) -> list[dict]:
        return [{
            "name": p.name, "kind": p.kind, "version": p.version(),
            "state": p.state.value, "capabilities": p.capabilities(),
            "error": p.error,
        } for p in self._plugins.values()]

    def health_all(self) -> dict:
        reports = {p.name: p.health() for p in self._plugins.values()}
        ok = all(r["ok"] for r in reports.values())
        return {"ok": ok, "plugins": reports,
                "running": sum(1 for r in reports.values() if r["ok"]),
                "total": len(reports)}


_manager: PluginManager | None = None


def get_plugin_manager() -> PluginManager:
    global _manager
    if _manager is None:
        _manager = PluginManager()
    return _manager


def reset_plugin_manager() -> None:
    global _manager
    _manager = None
