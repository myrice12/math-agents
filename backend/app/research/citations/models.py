"""Additional citation-specific models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class CitationValidationResult(BaseModel):
    """Validation results for a set of references and citations."""

    valid_reference_ids: list[str] = Field(default_factory=list)
    unresolved_reference_ids: list[str] = Field(default_factory=list)
    synthetic_reference_ids: list[str] = Field(default_factory=list)
    unsupported_claims: list[str] = Field(default_factory=list)
    invalid_citation_keys: list[str] = Field(default_factory=list)

