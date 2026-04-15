"""Structured trace events for the orchestration lifecycle."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def trace_time() -> str:
    """Return a normalized trace timestamp."""

    return datetime.now(timezone.utc).isoformat()


class TraceStatus(str, Enum):
    """Status for a trace event."""

    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"
    WARNING = "warning"
    CHECKPOINT = "checkpoint"


class TraceEvent(BaseModel):
    """A machine-readable record of a major orchestration step."""

    event_id: str = Field(default_factory=lambda: str(uuid4()))
    task_id: str
    stage: str
    role: str
    status: TraceStatus
    message: str = ""
    timestamp: str = Field(default_factory=trace_time)
    input_snapshot: dict[str, Any] = Field(default_factory=dict)
    output_snapshot: dict[str, Any] = Field(default_factory=dict)
    artifact_paths: list[str] = Field(default_factory=list)

