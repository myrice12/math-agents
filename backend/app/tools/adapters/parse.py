"""Parser adapter implementations."""

from __future__ import annotations

from app.tools.adapters.base import BaseDocumentParseAdapter
from app.tools.adapters.mock import MockDocumentParseAdapter

__all__ = ["BaseDocumentParseAdapter", "MockDocumentParseAdapter"]
