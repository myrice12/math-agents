"""Persistence and recovery for the research workspace."""

from __future__ import annotations

from pathlib import Path

from app.research.workspace.models import ProblemSummary, ResearchWorkspace, WorkspaceMetadata
from app.research.workspace.serializer import WorkspaceSerializer


class WorkspaceStore:
    """Persist a workspace to disk and recover it later."""

    def __init__(self, work_dir: str):
        self.work_dir = Path(work_dir)
        self.workspace_dir = self.work_dir / "workspace"
        self.state_path = self.workspace_dir / "state.json"
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

    def exists(self) -> bool:
        """Return whether a saved workspace exists."""

        return self.state_path.exists()

    def create(self, task_id: str, raw_problem: str = "") -> ResearchWorkspace:
        """Create a new empty workspace."""

        workspace = ResearchWorkspace(
            metadata=WorkspaceMetadata(task_id=task_id, work_dir=str(self.work_dir)),
            problem_summary=ProblemSummary(raw_problem=raw_problem),
        )
        self.save(workspace)
        return workspace

    def load(self) -> ResearchWorkspace:
        """Load a saved workspace."""

        return WorkspaceSerializer.load(self.state_path)

    def save(self, workspace: ResearchWorkspace) -> None:
        """Save workspace state to disk."""

        workspace.touch()
        WorkspaceSerializer.save(self.state_path, workspace)

    def create_or_load(self, task_id: str, raw_problem: str = "") -> ResearchWorkspace:
        """Load an existing workspace or create a new one."""

        if self.exists():
            workspace = self.load()
            workspace.metadata.resume_count += 1
            workspace.touch(status="resumed")
            self.save(workspace)
            return workspace
        return self.create(task_id=task_id, raw_problem=raw_problem)

    def recover(self) -> ResearchWorkspace | None:
        """Recover a workspace if it exists."""

        if not self.exists():
            return None
        return self.load()

