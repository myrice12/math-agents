"""Base tool adapter protocols and result models."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class ToolCapability(BaseModel):
    """Descriptor for a tool capability."""

    name: str
    description: str = ""


class SearchHit(BaseModel):
    """Generic search hit."""

    title: str
    snippet: str = ""
    url: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)


class SearchResult(BaseModel):
    """Generic search result."""

    query: str
    hits: list[SearchHit] = Field(default_factory=list)


class ParseResult(BaseModel):
    """Generic parse output."""

    path: str
    media_type: str
    parser_name: str
    status: str = "ok"
    metadata: dict[str, Any] = Field(default_factory=dict)
    extracted_text: str = ""


class CodeExecutionResult(BaseModel):
    """Generic code execution result."""

    code: str
    stdout: str = ""
    stderr: str = ""
    success: bool = True
    artifacts: list[str] = Field(default_factory=list)
    raw_summary: str = ""


class ExportResult(BaseModel):
    """Generic export result."""

    primary_path: str
    additional_paths: list[str] = Field(default_factory=list)


class BaseToolAdapter(ABC):
    """Common interface for all adapters."""

    name: str = "base"
    capability: ToolCapability = ToolCapability(name="base")

    @abstractmethod
    def describe(self) -> ToolCapability:
        """Describe the adapter."""


class BaseWebSearchAdapter(BaseToolAdapter):
    """Web search interface."""

    @abstractmethod
    async def search(self, query: str, limit: int = 5) -> SearchResult:
        """Run a web search."""


class BasePaperSearchAdapter(BaseToolAdapter):
    """Paper search interface."""

    @abstractmethod
    async def search(self, query: str, limit: int = 5) -> SearchResult:
        """Run a paper search."""


class BaseDocumentParseAdapter(BaseToolAdapter):
    """Document parsing interface."""

    @abstractmethod
    def parse(self, path: str) -> ParseResult:
        """Parse a document."""


class BaseCodeExecutionAdapter(BaseToolAdapter):
    """Code execution interface."""

    @abstractmethod
    async def execute(
        self,
        *,
        task_id: str,
        work_dir: str,
        section: str,
        code: str,
    ) -> CodeExecutionResult:
        """Execute code."""


class BaseCitationAdapter(BaseToolAdapter):
    """Citation and BibTeX interface."""

    @abstractmethod
    def generate_bibtex(self, reference: dict[str, Any]) -> str:
        """Generate a BibTeX entry."""


class BaseExportAdapter(BaseToolAdapter):
    """Export interface."""

    @abstractmethod
    def export(self, *, task_id: str, work_dir: str, markdown_text: str) -> ExportResult:
        """Export generated content."""

