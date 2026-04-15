"""Experiment execution skill."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.research.skills.base import BaseSkill
from app.research.workspace.models import CandidateRoute, ExperimentRecord, RecordStatus


class ExperimentSkillInput(BaseModel):
    """Input for experiments."""

    selected_route: CandidateRoute


class ExperimentSkillOutput(BaseModel):
    """Output for experiments."""

    experiment_records: list[ExperimentRecord] = Field(default_factory=list)


class ExperimentSkill(BaseSkill[ExperimentSkillInput, ExperimentSkillOutput]):
    """Run experiments for route sections using the registered code adapter."""

    name = "experiment_skill"
    description = "Execute section-level experiments and record outputs."
    instructions = "Use legacy coder execution when available; otherwise run deterministic mock experiments."
    workflow_definition = [
        "Select route sections that require execution",
        "Run code execution adapter or legacy coder pipeline",
        "Persist experiment outputs, artifacts, and failures",
    ]
    input_model = ExperimentSkillInput
    output_model = ExperimentSkillOutput

    async def invoke(
        self, context, payload: ExperimentSkillInput
    ) -> ExperimentSkillOutput:
        legacy_runner = context.get_service("legacy_experiment_runner")
        if legacy_runner is not None:
            try:
                records = await legacy_runner(payload.selected_route)
                return ExperimentSkillOutput(experiment_records=records)
            except Exception:
                pass

        records: list[ExperimentRecord] = []
        for section_key, section_plan in payload.selected_route.section_plans.items():
            code = (
                f"print('Section: {section_key}')\n"
                f"print('Plan: {section_plan}')\n"
                "print('This is a deterministic baseline execution path.')\n"
            )
            result = await context.tool_registry.code_execution.execute(
                task_id=context.task_id,
                work_dir=context.work_dir,
                section=section_key,
                code=code,
            )
            records.append(
                ExperimentRecord(
                    section_key=section_key,
                    route_id=payload.selected_route.route_id,
                    status=RecordStatus.SUCCESS if result.success else RecordStatus.FAILED,
                    prompt=section_plan,
                    code=code,
                    summary=result.raw_summary or result.stdout,
                    outputs=[item for item in [result.stdout, result.stderr] if item],
                    created_artifacts=result.artifacts,
                    error_message=result.stderr if not result.success else "",
                    finished_at=context.workspace.metadata.updated_at,
                )
            )

        return ExperimentSkillOutput(experiment_records=records)
