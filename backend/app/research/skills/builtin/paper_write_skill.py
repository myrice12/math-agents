"""Paper writing skill."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.research.citations.validator import ReferenceValidator
from app.research.skills.base import BaseSkill
from app.research.workspace.models import (
    PaperOutline,
    PaperSection,
    ProblemSummary,
    RecordStatus,
    ReferenceRecord,
)


class PaperWriteSkillInput(BaseModel):
    """Input for paper writing."""

    problem_summary: ProblemSummary
    paper_outline: PaperOutline
    references: list[ReferenceRecord] = Field(default_factory=list)
    experiment_summaries: dict[str, str] = Field(default_factory=dict)
    assumptions: list[str] = Field(default_factory=list)


class PaperWriteSkillOutput(BaseModel):
    """Output for paper writing."""

    paper_outline: PaperOutline
    final_markdown: str
    removed_untrusted_citations: list[str] = Field(default_factory=list)


class PaperWriteSkill(BaseSkill[PaperWriteSkillInput, PaperWriteSkillOutput]):
    """Write a paper from experiments, references, and outline."""

    name = "paper_write_skill"
    description = "Compose a paper outline and markdown draft from workspace state."
    instructions = "Prefer legacy writer execution when available; otherwise synthesize a deterministic markdown draft and strip untrusted citations."
    workflow_definition = [
        "Fill outline sections using experiment summaries and assumptions",
        "Attach validated references only",
        "Export final markdown while flagging removed untrusted citations",
    ]
    input_model = PaperWriteSkillInput
    output_model = PaperWriteSkillOutput

    async def invoke(
        self, context, payload: PaperWriteSkillInput
    ) -> PaperWriteSkillOutput:
        legacy_writer = context.get_service("legacy_paper_writer")
        if legacy_writer is not None:
            try:
                return await legacy_writer(payload)
            except Exception:
                pass

        validator = ReferenceValidator()
        removed_untrusted_citations: list[str] = []
        verified_references = []
        for reference in payload.references:
            validator.validate_reference(reference)
            if reference.validation_state == "verified":
                verified_references.append(reference)
            else:
                removed_untrusted_citations.append(reference.title or reference.reference_id)

        sections: list[PaperSection] = []
        markdown_sections: list[str] = []
        for section in payload.paper_outline.sections:
            content = payload.experiment_summaries.get(section.key, "")
            if not content:
                if section.key == "RepeatQues":
                    content = payload.problem_summary.background or payload.problem_summary.raw_problem[:400]
                elif section.key == "modelAssumption":
                    content = "\n".join(f"- {item}" for item in payload.assumptions) or "暂无显式假设。"
                else:
                    content = f"本节围绕“{section.title}”展开，当前为最小可用草稿。"
            section.content = content
            section.status = RecordStatus.SUCCESS
            section.citation_reference_ids = [
                reference.reference_id for reference in verified_references[:2]
            ]
            sections.append(section)
            markdown_sections.append(f"## {section.title}\n\n{content}")

        references_block = ["## 参考文献"]
        for index, reference in enumerate(verified_references, start=1):
            references_block.append(
                f"[^{index}]: {reference.citation_text or reference.title}"
            )
        final_markdown = "\n\n".join(markdown_sections + references_block)
        payload.paper_outline.sections = sections
        payload.paper_outline.completeness_score = (
            len([section for section in sections if section.content]) / max(len(sections), 1)
        )
        return PaperWriteSkillOutput(
            paper_outline=payload.paper_outline,
            final_markdown=final_markdown,
            removed_untrusted_citations=removed_untrusted_citations,
        )
