"""Export adapters."""

from __future__ import annotations

from pathlib import Path

from app.tools.adapters.base import BaseExportAdapter, ExportResult, ToolCapability
from app.utils.common_utils import md_2_docx


class PandocExportAdapter(BaseExportAdapter):
    """Export markdown and, when available, docx."""

    name = "pandoc_export"
    capability = ToolCapability(
        name="export", description="Markdown and docx export"
    )

    def __init__(self, export_docx: bool = True):
        self.export_docx = export_docx

    def describe(self) -> ToolCapability:
        return self.capability

    def export(self, *, task_id: str, work_dir: str, markdown_text: str) -> ExportResult:
        md_path = Path(work_dir) / "res.md"
        md_path.write_text(markdown_text, encoding="utf-8")
        additional_paths: list[str] = []
        if self.export_docx:
            try:
                md_2_docx(task_id)
                additional_paths.append(str(Path(work_dir) / "res.docx"))
            except Exception:
                # Keep markdown export working even when Pandoc or resources are unavailable.
                pass
        return ExportResult(primary_path=str(md_path), additional_paths=additional_paths)
