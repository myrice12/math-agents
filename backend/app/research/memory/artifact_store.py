"""A simple pluggable memory store without a vector database."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field

from app.research.workspace.models import ResearchWorkspace


def tokenize(value: str) -> set[str]:
    """Tokenize for a simple overlap-based retriever."""

    return set(token for token in re.split(r"\W+", (value or "").lower()) if token)


class MemoryItem(BaseModel):
    """Stored reusable artifact."""

    memory_id: str = Field(default_factory=lambda: str(uuid4()))
    task_id: str
    category: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class ArtifactMemoryStore:
    """Persist and retrieve reusable artifacts with a simple lexical scorer."""

    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[MemoryItem]:
        """Load all stored memory items."""

        if not self.path.exists():
            return []
        raw_items = json.loads(self.path.read_text(encoding="utf-8"))
        return [MemoryItem.model_validate(item) for item in raw_items]

    def save(self, items: list[MemoryItem]) -> None:
        """Persist memory items."""

        self.path.write_text(
            json.dumps([item.model_dump(mode="json") for item in items], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def add_item(self, item: MemoryItem) -> None:
        """Append one item."""

        items = self.load()
        items.append(item)
        self.save(items)

    def ingest_workspace(self, workspace: ResearchWorkspace) -> None:
        """Store useful reusable artifacts from a completed workspace."""

        items = self.load()
        for route in workspace.candidate_routes:
            items.append(
                MemoryItem(
                    task_id=workspace.metadata.task_id,
                    category="route",
                    text=f"{route.title} {route.summary}",
                    metadata={"route_id": route.route_id, "score": route.score},
                )
            )
        for experiment in workspace.experiment_records:
            category = "failed_experiment" if experiment.status == "failed" else "experiment"
            items.append(
                MemoryItem(
                    task_id=workspace.metadata.task_id,
                    category=category,
                    text=f"{experiment.section_key} {experiment.summary} {experiment.error_message}",
                    metadata={"experiment_id": experiment.experiment_id},
                )
            )
        for section in workspace.paper_outline.sections:
            if section.content:
                items.append(
                    MemoryItem(
                        task_id=workspace.metadata.task_id,
                        category="paper_structure",
                        text=f"{section.title} {section.content[:600]}",
                        metadata={"section_key": section.key},
                    )
                )
        for reference in workspace.references:
            if reference.title:
                items.append(
                    MemoryItem(
                        task_id=workspace.metadata.task_id,
                        category="reference",
                        text=f"{reference.title} {' '.join(reference.supported_claims)}",
                        metadata={"reference_id": reference.reference_id},
                    )
                )
        self.save(items)

    def retrieve(self, query: str, top_k: int = 5, category: str | None = None) -> list[MemoryItem]:
        """Retrieve similar items using token overlap."""

        query_tokens = tokenize(query)
        scored: list[tuple[int, MemoryItem]] = []
        for item in self.load():
            if category and item.category != category:
                continue
            score = len(query_tokens & tokenize(item.text))
            if score > 0:
                scored.append((score, item))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [item for _, item in scored[:top_k]]

