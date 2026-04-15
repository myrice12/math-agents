"""PDF/image/table ingestion with normalized intermediate representations."""

from __future__ import annotations

import csv
import os
from pathlib import Path
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field

from app.tools.adapters.parse import BaseDocumentParseAdapter, MockDocumentParseAdapter


class IngestedAsset(BaseModel):
    """Normalized representation of an uploaded asset."""

    asset_id: str = Field(default_factory=lambda: str(uuid4()))
    path: str
    media_type: str
    parser_name: str
    parser_status: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    extracted_text: str = ""


class IngestionPipeline:
    """Ingest workspace files and normalize metadata for future multimodal use."""

    def __init__(self, parser: BaseDocumentParseAdapter | None = None):
        self.parser = parser or MockDocumentParseAdapter()

    def ingest_directory(self, work_dir: str) -> list[IngestedAsset]:
        """Ingest all supported files in a directory."""

        assets: list[IngestedAsset] = []
        for file_name in sorted(os.listdir(work_dir)):
            file_path = Path(work_dir) / file_name
            if file_path.is_file():
                assets.append(self.ingest_path(str(file_path)))
        return assets

    def ingest_path(self, path: str) -> IngestedAsset:
        """Ingest a single file path."""

        parsed = self.parser.parse(path)
        metadata = dict(parsed.metadata)
        suffix = Path(path).suffix.lower()
        if suffix == ".csv":
            metadata.update(self._csv_metadata(path))
        return IngestedAsset(
            path=path,
            media_type=parsed.media_type,
            parser_name=parsed.parser_name,
            parser_status=parsed.status,
            metadata=metadata,
            extracted_text=parsed.extracted_text,
        )

    def _csv_metadata(self, path: str) -> dict[str, Any]:
        """Extract light metadata for CSV files."""

        with open(path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        if not rows:
            return {"row_count": 0, "column_count": 0, "headers": []}
        return {
            "row_count": max(len(rows) - 1, 0),
            "column_count": len(rows[0]),
            "headers": rows[0],
        }

