"""Workspace serialization helpers."""

from __future__ import annotations

import json
from pathlib import Path

from app.research.workspace.models import ResearchWorkspace


class WorkspaceSerializer:
    """Serialize and deserialize workspace state."""

    @staticmethod
    def save(path: Path, workspace: ResearchWorkspace) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(workspace.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    @staticmethod
    def load(path: Path) -> ResearchWorkspace:
        return ResearchWorkspace.model_validate_json(path.read_text(encoding="utf-8"))

