"""Lifecycle hooks for the orchestrator."""

from __future__ import annotations

from collections.abc import Callable


LifecycleHook = Callable[..., None]


class LifecycleHooks:
    """Minimal hook registry for before/after/error events."""

    def __init__(self):
        self.before_stage: list[LifecycleHook] = []
        self.after_stage: list[LifecycleHook] = []
        self.on_error: list[LifecycleHook] = []

    def emit_before(self, *args, **kwargs) -> None:
        for hook in self.before_stage:
            hook(*args, **kwargs)

    def emit_after(self, *args, **kwargs) -> None:
        for hook in self.after_stage:
            hook(*args, **kwargs)

    def emit_error(self, *args, **kwargs) -> None:
        for hook in self.on_error:
            hook(*args, **kwargs)
