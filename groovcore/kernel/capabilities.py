"""Capability Registry — capabilities are first-class citizens.

Current (v1):  Task → Agent
Future  (v2):  Task → Capability Registry → Best Plugin → Best Agent → Execution

A capability (e.g. `governance:seal`, `knowledge:recall`,
`payments:capture`, `temple:invoke`) is registered by exactly the
plugins that provide it. Resolution prefers RUNNING plugins; a stopped
or failed plugin is invisible to the court.
"""
from core.logging import get_logger
from kernel.plugin import PluginState

log = get_logger("groovcore.kernel.capabilities")


class CapabilityRegistry:
    def __init__(self):
        # capability -> list of provider names (plugins)
        self._providers: dict[str, list[str]] = {}

    def register(self, capability: str, plugin_name: str) -> None:
        providers = self._providers.setdefault(capability, [])
        if plugin_name not in providers:
            providers.append(plugin_name)

    def register_plugin(self, plugin) -> None:
        for cap in plugin.capabilities():
            self.register(cap, plugin.name)
        if plugin.capabilities():
            log.info(f"capabilities registered for {plugin.name}: {len(plugin.capabilities())}")

    def providers(self, capability: str) -> list[str]:
        return list(self._providers.get(capability, []))

    def resolve(self, capability: str, manager=None) -> str | None:
        """Best provider for a capability. RUNNING plugins win; first
        registration breaks ties. Returns plugin name or None."""
        candidates = self.providers(capability)
        if manager is not None:
            running = [n for n in candidates
                       if (p := manager.get(n)) and p.state == PluginState.RUNNING]
            if running:
                return running[0]
            return None
        return candidates[0] if candidates else None

    def list(self) -> list[dict]:
        return [{"capability": cap, "providers": providers}
                for cap, providers in sorted(self._providers.items())]

    def count(self) -> int:
        return len(self._providers)


_registry: CapabilityRegistry | None = None


def get_capability_registry() -> CapabilityRegistry:
    global _registry
    if _registry is None:
        _registry = CapabilityRegistry()
    return _registry


def reset_capability_registry() -> None:
    global _registry
    _registry = None
