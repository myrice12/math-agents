"""Reference verification and citation consistency checks."""

from __future__ import annotations

from app.research.citations.models import CitationValidationResult
from app.research.citations.normalize import (
    extract_reference_definitions,
    extract_reference_keys,
    normalize_text,
)
from app.research.workspace.models import ReferenceRecord, ResearchWorkspace, ValidationState


class ReferenceValidator:
    """Validate references and detect unsupported or synthetic citations."""

    def validate_reference(self, reference: ReferenceRecord) -> ReferenceRecord:
        """Update the validation state of one reference."""

        if reference.doi or (
            reference.title and reference.publication_year and reference.authors
        ):
            reference.validation_state = ValidationState.VERIFIED
        elif reference.title or reference.citation_text:
            reference.validation_state = ValidationState.UNRESOLVED
        else:
            reference.validation_state = ValidationState.SYNTHETIC_OR_UNTRUSTED
        return reference

    def validate_workspace(
        self,
        workspace: ResearchWorkspace,
        *,
        paper_text: str = "",
        claims: list[str] | None = None,
    ) -> CitationValidationResult:
        """Validate references and in-text citation consistency for a workspace."""

        result = CitationValidationResult()
        definitions = extract_reference_definitions(paper_text)
        known_keys: set[str] = set(definitions.keys())
        normalized_reference_texts = {}

        for reference in workspace.references:
            self.validate_reference(reference)
            normalized_reference_texts[normalize_text(reference.title)] = reference
            normalized_reference_texts[normalize_text(reference.citation_text)] = reference
            key = reference.reference_id
            if reference.validation_state == ValidationState.VERIFIED:
                result.valid_reference_ids.append(key)
            elif reference.validation_state == ValidationState.UNRESOLVED:
                result.unresolved_reference_ids.append(key)
            else:
                result.synthetic_reference_ids.append(key)

        for citation_key in extract_reference_keys(paper_text):
            if citation_key not in known_keys:
                result.invalid_citation_keys.append(citation_key)

        for citation_key, citation_text in definitions.items():
            normalized = normalize_text(citation_text)
            if normalized and normalized not in normalized_reference_texts:
                result.synthetic_reference_ids.append(f"inline:{citation_key}")

        if claims:
            for claim in claims:
                claim_supported = any(
                    normalize_text(claim) in " ".join(
                        normalize_text(item) for item in reference.supported_claims
                    )
                    for reference in workspace.references
                    if reference.validation_state == ValidationState.VERIFIED
                )
                if not claim_supported:
                    result.unsupported_claims.append(claim)

        if paper_text:
            for reference in workspace.references:
                if reference.validation_state == ValidationState.SYNTHETIC_OR_UNTRUSTED:
                    if reference.reference_id not in result.synthetic_reference_ids:
                        result.synthetic_reference_ids.append(reference.reference_id)

        return result
