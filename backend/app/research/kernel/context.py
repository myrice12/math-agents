"""Shared orchestration context."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.research.memory.artifact_store import ArtifactMemoryStore
from app.research.tracing.events import TraceEvent, TraceStatus
from app.research.tracing.writer import TraceRecorder
from app.research.workspace.models import ResearchWorkspace
from app.research.workspace.store import WorkspaceStore
from app.tools.adapters.registry import ToolRegistry


@dataclass
class ResearchContext:
    """Shared runtime state for the research orchestrator."""

    task_id: str
    work_dir: str
    problem: Any
    workspace: ResearchWorkspace
    workspace_store: WorkspaceStore
    trace_recorder: TraceRecorder
    tool_registry: ToolRegistry
    config: dict[str, Any] = field(default_factory=dict)
    memory_store: ArtifactMemoryStore | None = None
    services: dict[str, Any] = field(default_factory=dict)

    def save_workspace(self, status: str | None = None) -> None:
        """Persist the current workspace."""

        self.workspace.touch(status=status)
        self.workspace_store.save(self.workspace)

    def add_note(self, key: str, value: Any) -> None:
        """Attach transient or persisted notes to the workspace."""

        self.workspace.notes[key] = value
        self.save_workspace()

    def get_service(self, key: str, default: Any = None) -> Any:
        """Fetch an injected runtime service."""

        return self.services.get(key, default)

    def trace(
        self,
        *,
        stage: str,
        role: str,
        status: TraceStatus,
        message: str = "",
        input_snapshot: dict[str, Any] | None = None,
        output_snapshot: dict[str, Any] | None = None,
        artifact_paths: list[str] | None = None,
    ) -> None:
        """Append a structured trace event."""

        self.trace_recorder.append(
            TraceEvent(
                task_id=self.task_id,
                stage=stage,
                role=role,
                status=status,
                message=message,
                input_snapshot=input_snapshot or {},
                output_snapshot=output_snapshot or {},
                artifact_paths=artifact_paths or [],
            )
        )
