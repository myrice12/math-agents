"""Mock adapters for offline or test-mode execution."""

from __future__ import annotations

import os
from pathlib import Path

from app.research.citations.bibtex import BibtexAdapter
from app.tools.adapters.base import (
    BaseCitationAdapter,
    BaseCodeExecutionAdapter,
    BaseDocumentParseAdapter,
    BaseExportAdapter,
    BasePaperSearchAdapter,
    BaseWebSearchAdapter,
    CodeExecutionResult,
    ExportResult,
    ParseResult,
    SearchHit,
    SearchResult,
    ToolCapability,
)


class MockWebSearchAdapter(BaseWebSearchAdapter):
    """Deterministic mock web search."""

    name = "mock_web_search"
    capability = ToolCapability(name="web_search", description="Offline mock web search")

    def describe(self) -> ToolCapability:
        return self.capability

    async def search(self, query: str, limit: int = 5) -> SearchResult:
        hits = [
            SearchHit(
                title=f"Mock web result {index + 1} for {query}",
                snippet="Offline mock result. Replace with a real search integration when credentials are available.",
                metadata={"rank": index + 1},
            )
            for index in range(limit)
        ]
        return SearchResult(query=query, hits=hits)


class MockPaperSearchAdapter(BasePaperSearchAdapter):
    """Deterministic mock paper search."""

    name = "mock_paper_search"
    capability = ToolCapability(name="paper_search", description="Offline mock paper search")

    def describe(self) -> ToolCapability:
        return self.capability

    async def search(self, query: str, limit: int = 5) -> SearchResult:
        hits = []
        for index in range(limit):
            hits.append(
                SearchHit(
                    title=f"Mock Paper {index + 1}: {query}",
                    snippet="This is a mock literature result used when no external paper API is configured.",
                    url=f"https://example.com/mock-paper/{index + 1}",
                    metadata={
                        "authors": ["Mock Author"],
                        "publication_year": 2024,
                        "doi": f"10.0000/mock.{index + 1}",
                    },
                )
            )
        return SearchResult(query=query, hits=hits)


class MockDocumentParseAdapter(BaseDocumentParseAdapter):
    """Best-effort local parser with no multimodal dependency."""

    name = "mock_document_parser"
    capability = ToolCapability(name="document_parser", description="Best-effort local parser")

    def describe(self) -> ToolCapability:
        return self.capability

    def parse(self, path: str) -> ParseResult:
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        media_type = {
            ".pdf": "pdf",
            ".png": "image",
            ".jpg": "image",
            ".jpeg": "image",
            ".csv": "table",
            ".xlsx": "table",
            ".docx": "document",
            ".txt": "text",
            ".md": "markdown",
        }.get(suffix, "binary")
        extracted_text = ""
        status = "metadata_only"
        if suffix in {".txt", ".md"}:
            extracted_text = file_path.read_text(encoding="utf-8", errors="ignore")[:5000]
            status = "ok"
        metadata = {
            "file_name": file_path.name,
            "extension": suffix,
            "size_bytes": os.path.getsize(file_path),
        }
        return ParseResult(
            path=path,
            media_type=media_type,
            parser_name=self.name,
            status=status,
            metadata=metadata,
            extracted_text=extracted_text,
        )


class MockCodeExecutionAdapter(BaseCodeExecutionAdapter):
    """Safe mock executor for tests and dry-runs."""

    name = "mock_code_execution"
    capability = ToolCapability(name="code_execution", description="Offline mock code executor")

    def describe(self) -> ToolCapability:
        return self.capability

    async def execute(
        self,
        *,
        task_id: str,
        work_dir: str,
        section: str,
        code: str,
    ) -> CodeExecutionResult:
        artifact_path = os.path.join(work_dir, f"{section}_mock.txt")
        Path(artifact_path).write_text("mock execution artifact", encoding="utf-8")
        return CodeExecutionResult(
            code=code,
            stdout="mock execution completed",
            success=True,
            artifacts=[artifact_path],
            raw_summary=f"Mock code execution completed for {section}.",
        )


class MockCitationAdapter(BaseCitationAdapter):
    """BibTeX adapter backed by the lightweight generator."""

    name = "mock_citation"
    capability = ToolCapability(name="citation", description="Offline citation/BibTeX generator")

    def __init__(self):
        self._bibtex = BibtexAdapter()

    def describe(self) -> ToolCapability:
        return self.capability

    def generate_bibtex(self, reference: dict) -> str:
        from app.research.workspace.models import ReferenceRecord

        record = ReferenceRecord.model_validate(reference)
        return self._bibtex.build(record)


class MockExportAdapter(BaseExportAdapter):
    """Simple markdown export for dry-runs."""

    name = "mock_export"
    capability = ToolCapability(name="export", description="Offline markdown export")

    def describe(self) -> ToolCapability:
        return self.capability

    def export(self, *, task_id: str, work_dir: str, markdown_text: str) -> ExportResult:
        md_path = os.path.join(work_dir, "res.md")
        Path(md_path).write_text(markdown_text, encoding="utf-8")
        return ExportResult(primary_path=md_path)
