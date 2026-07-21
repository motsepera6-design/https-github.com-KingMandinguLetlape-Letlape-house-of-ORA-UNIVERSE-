"""GROOVCORE Kernel — the platform layer (v2.0 Wave 1).

Principle Zero:
  Nothing bypasses Groovcore.
  Nothing is hardcoded inside Groovcore.
  Everything plugs into Groovcore.

Groovcore is no longer an application. Groovcore is now a platform.
"""
from kernel.plugin import GroovcorePlugin, PluginState
from kernel.manager import PluginManager, get_plugin_manager, reset_plugin_manager
from kernel.capabilities import CapabilityRegistry, get_capability_registry, reset_capability_registry

__all__ = [
    "GroovcorePlugin", "PluginState",
    "PluginManager", "get_plugin_manager", "reset_plugin_manager",
    "CapabilityRegistry", "get_capability_registry", "reset_capability_registry",
]
