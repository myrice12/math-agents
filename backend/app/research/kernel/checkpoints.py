"""HIL checkpoint creation and resolution."""

from __future__ import annotations

from enum import Enum

from app.research.workspace.models import (
    CheckpointRecord,
    CheckpointStatus,
    CheckpointType,
    ResearchWorkspace,
)


class HILMode(str, Enum):
    """How HIL checkpoints are handled."""

    AUTO_APPROVE = "auto_approve"
    PAUSE = "pause"
    RECORD_ONLY = "record_only"


class CheckpointRequired(RuntimeError):
    """Raised when a run should pause for human input."""


class CheckpointManager:
    """Manage workspace checkpoints."""

    def __init__(self, workspace: ResearchWorkspace, mode: HILMode = HILMode.AUTO_APPROVE):
        self.workspace = workspace
        self.mode = mode

    def create(
        self,
        *,
        checkpoint_type: CheckpointType,
        title: str,
        details: str,
        metadata: dict | None = None,
    ) -> CheckpointRecord:
        """Create and possibly auto-resolve a checkpoint."""

        checkpoint = CheckpointRecord(
            checkpoint_type=checkpoint_type,
            title=title,
            details=details,
            metadata=metadata or {},
        )
        if self.mode == HILMode.AUTO_APPROVE:
            checkpoint.status = CheckpointStatus.AUTO_APPROVED
            checkpoint.decision = "auto_approved"
            checkpoint.resolved_at = checkpoint.created_at
        self.workspace.checkpoints.append(checkpoint)
        self.workspace.touch()
        if self.mode == HILMode.PAUSE:
            raise CheckpointRequired(
                f"Checkpoint {checkpoint.checkpoint_id} requires approval: {checkpoint.title}"
            )
        return checkpoint

    def resolve(self, checkpoint_id: str, *, approve: bool, decision: str = "") -> CheckpointRecord:
        """Approve or reject a checkpoint."""

        for checkpoint in self.workspace.checkpoints:
            if checkpoint.checkpoint_id == checkpoint_id:
                checkpoint.status = (
                    CheckpointStatus.APPROVED if approve else CheckpointStatus.REJECTED
                )
                checkpoint.decision = decision or ("approved" if approve else "rejected")
                checkpoint.resolved_at = checkpoint.created_at
                self.workspace.touch()
                return checkpoint
        raise KeyError(f"Checkpoint {checkpoint_id} not found")
