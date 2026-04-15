"""Artifact registration helpers for the research workspace."""

from __future__ import annotations

from app.research.workspace.models import ArtifactKind, ArtifactRecord, ResearchWorkspace


def register_artifact(
    workspace: ResearchWorkspace,
    *,
    kind: ArtifactKind,
    path: str,
    description: str = "",
    metadata: dict | None = None,
) -> ArtifactRecord:
    """Register a new artifact on the workspace and return it."""

    artifact = ArtifactRecord(
        kind=kind,
        path=path,
        description=description,
        metadata=metadata or {},
    )
    workspace.artifacts.append(artifact)
    workspace.touch()
    return artifact

