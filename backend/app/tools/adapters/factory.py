"""Factory for default tool registry setup."""

from __future__ import annotations

from app.config.setting import settings
from app.tools.adapters.code import InterpreterCodeExecutionAdapter
from app.tools.adapters.export import PandocExportAdapter
from app.tools.adapters.mock import (
    MockCitationAdapter,
    MockCodeExecutionAdapter,
    MockDocumentParseAdapter,
    MockPaperSearchAdapter,
    MockWebSearchAdapter,
)
from app.tools.adapters.registry import ToolRegistry


def build_default_tool_registry(
    *,
    task_id: str,
    code_interpreter=None,
    use_mocks: bool = False,
) -> ToolRegistry:
    """Build a registry with production adapters when possible and mocks otherwise."""

    registry = ToolRegistry()
    registry.register_web_search(MockWebSearchAdapter())
    registry.register_document_parser(MockDocumentParseAdapter())
    registry.register_citation(MockCitationAdapter())
    registry.register_export(PandocExportAdapter())

    if use_mocks or code_interpreter is None:
        code_adapter = MockCodeExecutionAdapter()
    else:
        code_adapter = InterpreterCodeExecutionAdapter(code_interpreter)
    registry.register_code_execution(code_adapter)

    if use_mocks or not settings.OPENALEX_EMAIL:
        registry.register_paper_search(MockPaperSearchAdapter())
    else:
        from app.tools.adapters.paper import OpenAlexPaperSearchAdapter
        from app.tools.openalex_scholar import OpenAlexScholar

        scholar = OpenAlexScholar(task_id=task_id, email=settings.OPENALEX_EMAIL)
        registry.register_paper_search(OpenAlexPaperSearchAdapter(scholar))

    return registry
