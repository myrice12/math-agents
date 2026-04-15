"""Replaceable registry for unified tool adapters."""

from __future__ import annotations

from app.tools.adapters.base import (
    BaseCitationAdapter,
    BaseCodeExecutionAdapter,
    BaseDocumentParseAdapter,
    BaseExportAdapter,
    BasePaperSearchAdapter,
    BaseWebSearchAdapter,
)


class ToolRegistry:
    """A lightweight, replaceable MCP-style tool registry."""

    def __init__(self):
        self._web_search: BaseWebSearchAdapter | None = None
        self._paper_search: BasePaperSearchAdapter | None = None
        self._document_parser: BaseDocumentParseAdapter | None = None
        self._code_execution: BaseCodeExecutionAdapter | None = None
        self._citation: BaseCitationAdapter | None = None
        self._export: BaseExportAdapter | None = None

    def register_web_search(self, adapter: BaseWebSearchAdapter) -> None:
        self._web_search = adapter

    def register_paper_search(self, adapter: BasePaperSearchAdapter) -> None:
        self._paper_search = adapter

    def register_document_parser(self, adapter: BaseDocumentParseAdapter) -> None:
        self._document_parser = adapter

    def register_code_execution(self, adapter: BaseCodeExecutionAdapter) -> None:
        self._code_execution = adapter

    def register_citation(self, adapter: BaseCitationAdapter) -> None:
        self._citation = adapter

    def register_export(self, adapter: BaseExportAdapter) -> None:
        self._export = adapter

    @property
    def web_search(self) -> BaseWebSearchAdapter:
        if self._web_search is None:
            raise RuntimeError("Web search adapter has not been registered")
        return self._web_search

    @property
    def paper_search(self) -> BasePaperSearchAdapter:
        if self._paper_search is None:
            raise RuntimeError("Paper search adapter has not been registered")
        return self._paper_search

    @property
    def document_parser(self) -> BaseDocumentParseAdapter:
        if self._document_parser is None:
            raise RuntimeError("Document parser adapter has not been registered")
        return self._document_parser

    @property
    def code_execution(self) -> BaseCodeExecutionAdapter:
        if self._code_execution is None:
            raise RuntimeError("Code execution adapter has not been registered")
        return self._code_execution

    @property
    def citation(self) -> BaseCitationAdapter:
        if self._citation is None:
            raise RuntimeError("Citation adapter has not been registered")
        return self._citation

    @property
    def export(self) -> BaseExportAdapter:
        if self._export is None:
            raise RuntimeError("Export adapter has not been registered")
        return self._export
