"""Trace recorder that appends JSONL events."""

from __future__ import annotations

import json
from pathlib import Path

from app.research.tracing.events import TraceEvent


class TraceRecorder:
    """Append structured trace events to JSONL files."""

    def __init__(self, work_dir: str):
        self.trace_dir = Path(work_dir) / "workspace"
        self.trace_dir.mkdir(parents=True, exist_ok=True)
        self.trace_path = self.trace_dir / "trace.jsonl"

    def append(self, event: TraceEvent) -> None:
        """Append one event to the trace log."""

        with self.trace_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event.model_dump(mode="json"), ensure_ascii=False))
            f.write("\n")

    def read_all(self) -> list[TraceEvent]:
        """Read all trace events."""

        if not self.trace_path.exists():
            return []
        events: list[TraceEvent] = []
        for line in self.trace_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                events.append(TraceEvent.model_validate_json(line))
        return events

