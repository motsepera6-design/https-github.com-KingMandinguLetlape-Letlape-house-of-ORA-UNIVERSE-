"""Plugin protocol — every subsystem implements one lifecycle.

A plugin is anything that serves the kingdom: agents, workflows,
knowledge, blockchain anchors, temples, payments, analytics.
"""
from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any


class PluginState(StrEnum):
    REGISTERED = "REGISTERED"
    INITIALIZED = "INITIALIZED"
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"
    FAILED = "FAILED"


class PluginContext:
    """What the platform hands a plugin at initialize(): shared services."""

    def __init__(self, settings=None, bus=None, db=None):
        self.settings = settings
        self.bus = bus
        self.db = db


class GroovcorePlugin(ABC):
    """One lifecycle to rule every subsystem."""

    name: str = "unnamed"
    kind: str = "core"          # agent | workflow | knowledge | blockchain | temple | payment | analytics | core

    def __init__(self):
        self.state = PluginState.REGISTERED
        self.error: str = ""

    # ---- lifecycle -------------------------------------------------
    def initialize(self, ctx: PluginContext) -> None:
        self.state = PluginState.INITIALIZED

    def start(self) -> None:
        self.state = PluginState.RUNNING

    def stop(self) -> None:
        self.state = PluginState.STOPPED

    # ---- introspection ---------------------------------------------
    @abstractmethod
    def capabilities(self) -> list[str]:
        """Capabilities this plugin provides, e.g. ['governance:seal']."""

    @abstractmethod
    def version(self) -> str: ...

    def health(self) -> dict[str, Any]:
        return {"name": self.name, "state": self.state.value,
                "ok": self.state == PluginState.RUNNING, "error": self.error}

    def fail(self, exc: Exception) -> None:
        self.state = PluginState.FAILED
        self.error = str(exc)
