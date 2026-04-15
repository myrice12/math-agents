"""Web search adapters."""

from __future__ import annotations

from app.tools.adapters.base import BaseWebSearchAdapter
from app.tools.adapters.mock import MockWebSearchAdapter

__all__ = ["BaseWebSearchAdapter", "MockWebSearchAdapter"]
