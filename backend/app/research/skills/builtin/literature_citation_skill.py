"""Literature retrieval and citation validation skill."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.research.citations.validator import ReferenceValidator
from app.research.skills.base import BaseSkill
from app.research.workspace.models import ReferenceRecord


class LiteratureCitationSkillInput(BaseModel):
    """Input for literature retrieval."""

    queries: list[str]
    claims: list[str] = Field(default_factory=list)


class LiteratureCitationSkillOutput(BaseModel):
    """Output for literature retrieval."""

    references: list[ReferenceRecord] = Field(default_factory=list)
    unsupported_claims: list[str] = Field(default_factory=list)


class LiteratureCitationSkill(
    BaseSkill[LiteratureCitationSkillInput, LiteratureCitationSkillOutput]
):
    """Search papers and attach validation state."""

    name = "literature_citation_skill"
    description = "Retrieve literature, normalize metadata, and mark verification state."
    instructions = "Always route references through the validator before returning them."
    workflow_definition = [
        "Search papers for each query",
        "Normalize metadata and generate BibTeX",
        "Validate references and mark unsupported claims",
    ]
    input_model = LiteratureCitationSkillInput
    output_model = LiteratureCitationSkillOutput

    async def invoke(
        self, context, payload: LiteratureCitationSkillInput
    ) -> LiteratureCitationSkillOutput:
        references: list[ReferenceRecord] = []
        validator = ReferenceValidator()
        for query in payload.queries:
            search_result = await context.tool_registry.paper_search.search(query, limit=5)
            for hit in search_result.hits:
                reference = ReferenceRecord(
                    title=hit.title,
                    authors=hit.metadata.get("authors", []),
                    publication_year=hit.metadata.get("publication_year"),
                    doi=hit.metadata.get("doi", ""),
                    url=hit.url,
                    source_query=query,
                    source_adapter=context.tool_registry.paper_search.name,
                    citation_text=hit.metadata.get("citation_format", hit.title),
                    supported_claims=[query],
                )
                reference.bibtex = context.tool_registry.citation.generate_bibtex(
                    reference.model_dump(mode="json")
                )
                references.append(validator.validate_reference(reference))

        unsupported_claims = []
        verified_claims = {
            claim
            for reference in references
            if reference.validation_state == "verified"
            for claim in reference.supported_claims
        }
        for claim in payload.claims:
            if claim not in verified_claims:
                unsupported_claims.append(claim)

        return LiteratureCitationSkillOutput(
            references=references,
            unsupported_claims=unsupported_claims,
        )
