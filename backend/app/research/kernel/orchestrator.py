"""Lightweight research orchestrator that upgrades the legacy workflow."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

from app.config.setting import settings
from app.research.citations.normalize import extract_reference_definitions, extract_reference_keys, normalize_text
from app.research.citations.validator import ReferenceValidator
from app.research.ingest.pipeline import IngestionPipeline
from app.research.kernel.checkpoints import CheckpointManager, HILMode
from app.research.kernel.context import ResearchContext
from app.research.kernel.lifecycle import LifecycleHooks
from app.research.kernel.roles import ResearchRole
from app.research.memory.artifact_store import ArtifactMemoryStore
from app.research.skills.builtin import (
    ExperimentSkill,
    LiteratureCitationSkill,
    PaperWriteSkill,
    ProblemParseSkill,
    RouteSelectSkill,
)
from app.research.skills.builtin.paper_write_skill import PaperWriteSkillInput
from app.research.skills.registry import SkillRegistry
from app.research.tracing.events import TraceStatus
from app.research.tracing.writer import TraceRecorder
from app.research.workspace.artifacts import register_artifact
from app.research.workspace.models import (
    ArtifactKind,
    CheckpointType,
    RecordStatus,
    ResearchWorkspace,
    utc_now_iso,
)
from app.research.workspace.store import WorkspaceStore
from app.tools.adapters.factory import build_default_tool_registry
from app.utils.common_utils import create_work_dir


@dataclass
class OrchestratorConfig:
    """Minimal orchestrator configuration."""

    hil_mode: HILMode = HILMode.AUTO_APPROVE
    resume: bool = True
    use_mocks: bool = False


class LegacyPipelineBridge:
    """Wrap the existing workflow components behind a modular interface."""

    def __init__(self, problem, work_dir: str):
        self.problem = problem
        self.work_dir = work_dir
        self.initialized = False
        self.available = False
        self.questions = None
        self.modeler_response = None
        self.config_template = None
        self.flows = None
        self.user_output = None
        self.code_results = {}

    async def initialize(self) -> bool:
        """Prepare the legacy runtime if all dependencies are available."""

        if self.initialized:
            return self.available
        try:
            from app.config.setting import settings
            from app.core.agents import CoordinatorAgent, CoderAgent, ModelerAgent, WriterAgent
            from app.core.flows import Flows
            from app.core.llm.llm_factory import LLMFactory
            from app.models.user_output import UserOutput
            from app.tools.interpreter_factory import create_interpreter
            from app.tools.notebook_serializer import NotebookSerializer
            from app.tools.openalex_scholar import OpenAlexScholar
            from app.utils.common_utils import get_config_template

            llm_factory = LLMFactory(self.problem.task_id)
            coordinator_llm, modeler_llm, coder_llm, writer_llm = llm_factory.get_all_llms()
            self.coordinator_agent = CoordinatorAgent(self.problem.task_id, coordinator_llm)
            self.modeler_agent = ModelerAgent(self.problem.task_id, modeler_llm)
            notebook_serializer = NotebookSerializer(work_dir=self.work_dir)
            self.code_interpreter = await create_interpreter(
                task_id=self.problem.task_id,
                work_dir=self.work_dir,
                notebook_serializer=notebook_serializer,
            )
            scholar = OpenAlexScholar(task_id=self.problem.task_id, email=settings.OPENALEX_EMAIL)
            self.coder_agent = CoderAgent(
                task_id=self.problem.task_id,
                model=coder_llm,
                work_dir=self.work_dir,
                max_chat_turns=settings.MAX_CHAT_TURNS,
                max_retries=settings.MAX_RETRIES,
                code_interpreter=self.code_interpreter,
            )
            self.writer_agent = WriterAgent(
                task_id=self.problem.task_id,
                model=writer_llm,
                comp_template=self.problem.comp_template,
                format_output=self.problem.format_output,
                scholar=scholar,
            )
            self.get_config_template = get_config_template
            self.UserOutput = UserOutput
            self.Flows = Flows
            self.initialized = True
            self.available = True
            return True
        except Exception:
            self.initialized = True
            self.available = False
            return False

    async def close(self) -> None:
        """Cleanup the legacy runtime."""

        if self.available and getattr(self, "code_interpreter", None) is not None:
            try:
                await self.code_interpreter.cleanup()
            except Exception:
                pass

    async def parse_problem(self, problem_text: str) -> dict | None:
        """Use the legacy coordinator agent to parse a problem."""

        if not await self.initialize():
            return None
        coordinator_response = await self.coordinator_agent.run(problem_text)
        self.questions = coordinator_response.questions
        return {
            "title": coordinator_response.questions.get("title", ""),
            "background": coordinator_response.questions.get("background", ""),
            "objectives": [
                value
                for key, value in coordinator_response.questions.items()
                if key.startswith("ques")
            ],
            "raw_problem": problem_text,
            "questions": {
                key: value
                for key, value in coordinator_response.questions.items()
                if key.startswith("ques")
            },
            "parsed_question_count": coordinator_response.ques_count,
        }

    async def build_routes(self, questions: dict[str, str]) -> dict[str, str] | None:
        """Use the legacy modeler agent for route planning."""

        if not await self.initialize():
            return None
        from app.schemas.A2A import CoordinatorToModeler

        if self.questions is None:
            self.questions = {"ques_count": len(questions), **questions}
        coordinator_payload = CoordinatorToModeler(
            questions=self.questions,
            ques_count=self.questions.get("ques_count", len(questions)),
        )
        self.modeler_response = await self.modeler_agent.run(coordinator_payload)
        self.flows = self.Flows(self.questions)
        self.config_template = self.get_config_template(self.problem.comp_template)
        return self.modeler_response.questions_solution

    async def run_experiments(self, selected_route) -> list:
        """Run the legacy coder pipeline section by section."""

        if not await self.initialize():
            return []
        if self.questions is None or self.modeler_response is None:
            return []
        from app.research.workspace.models import ExperimentRecord

        if self.user_output is None:
            self.user_output = self.UserOutput(
                work_dir=self.work_dir,
                ques_count=self.questions.get("ques_count", 0),
            )

        solution_flows = self.flows.get_solution_flows(self.questions, self.modeler_response)
        records = []
        for key, value in solution_flows.items():
            coder_response = await self.coder_agent.run(
                prompt=value["coder_prompt"], subtask_title=key
            )
            self.code_results[key] = coder_response
            status = (
                RecordStatus.FAILED
                if (coder_response.code_response or "").startswith("任务失败")
                else RecordStatus.SUCCESS
            )
            records.append(
                ExperimentRecord(
                    section_key=key,
                    route_id=selected_route.route_id,
                    status=status,
                    prompt=value["coder_prompt"],
                    summary=coder_response.code_response or "",
                    outputs=[self.code_interpreter.get_code_output(key)],
                    created_artifacts=coder_response.created_images or [],
                    error_message=coder_response.code_response or "" if status == RecordStatus.FAILED else "",
                    finished_at=utc_now_iso(),
                )
            )
        return records

    async def write_paper(self, payload: PaperWriteSkillInput):
        """Use the legacy writer pipeline to produce the final paper."""

        if not await self.initialize():
            raise RuntimeError("Legacy writer is not available")
        from app.research.skills.builtin.paper_write_skill import PaperWriteSkillOutput

        if self.user_output is None:
            self.user_output = self.UserOutput(
                work_dir=self.work_dir,
                ques_count=self.questions.get("ques_count", 0),
            )

        for key, coder_response in self.code_results.items():
            writer_prompt = self.flows.get_writer_prompt(
                key,
                coder_response.code_response,
                self.code_interpreter,
                self.config_template,
            )
            writer_response = await self.writer_agent.run(
                writer_prompt,
                available_images=coder_response.created_images,
                sub_title=key,
            )
            self.user_output.set_res(key, writer_response)

        write_flows = self.flows.get_write_flows(
            self.user_output, self.config_template, self.problem.ques_all
        )
        for key, value in write_flows.items():
            writer_response = await self.writer_agent.run(prompt=value, sub_title=key)
            self.user_output.set_res(key, writer_response)

        final_markdown = self.user_output.get_result_to_save()
        result_map = self.user_output.get_res()
        for section in payload.paper_outline.sections:
            if section.key in result_map:
                section.content = result_map[section.key]["response_content"]
                section.status = RecordStatus.SUCCESS
        payload.paper_outline.completeness_score = (
            len([section for section in payload.paper_outline.sections if section.content])
            / max(len(payload.paper_outline.sections), 1)
        )
        return PaperWriteSkillOutput(
            paper_outline=payload.paper_outline,
            final_markdown=final_markdown,
            removed_untrusted_citations=[],
        )


class ResearchOrchestrator:
    """Orchestrate P0/P1 modular research stages while preserving legacy behavior."""

    def __init__(self, config: OrchestratorConfig | None = None):
        self.config = config or OrchestratorConfig()
        self.hooks = LifecycleHooks()

    def _build_skill_registry(self) -> SkillRegistry:
        registry = SkillRegistry()
        registry.register(ProblemParseSkill())
        registry.register(RouteSelectSkill())
        registry.register(LiteratureCitationSkill())
        registry.register(ExperimentSkill())
        registry.register(PaperWriteSkill())
        return registry

    def _seed_queries(self, workspace: ResearchWorkspace) -> list[str]:
        summary = workspace.problem_summary
        queries = []
        if summary.title:
            queries.append(summary.title)
        queries.extend(summary.objectives[:2])
        if not queries and summary.background:
            queries.append(summary.background[:120])
        return queries[:3]

    def _selected_route(self, workspace: ResearchWorkspace):
        for route in workspace.candidate_routes:
            if route.selected:
                return route
        return workspace.candidate_routes[0]

    def _paper_is_complete(self, workspace: ResearchWorkspace) -> bool:
        return any(section.content for section in workspace.paper_outline.sections)

    def _sanitize_untrusted_citations(
        self, markdown_text: str, workspace: ResearchWorkspace
    ) -> tuple[str, list[str]]:
        """Remove unresolved or unsupported citations from the final markdown."""

        definitions = extract_reference_definitions(markdown_text)
        inline_keys = set(extract_reference_keys(markdown_text))
        valid_reference_texts = {
            normalize_text(reference.title)
            for reference in workspace.references
            if reference.validation_state == "verified" and reference.title
        } | {
            normalize_text(reference.citation_text)
            for reference in workspace.references
            if reference.validation_state == "verified" and reference.citation_text
        }

        invalid_keys = {key for key in inline_keys if key not in definitions}
        unresolved_keys = {
            key
            for key, value in definitions.items()
            if normalize_text(value) not in valid_reference_texts
        }
        keys_to_remove = invalid_keys | unresolved_keys
        sanitized = markdown_text
        for key in keys_to_remove:
            sanitized = re.sub(rf"\[\^{re.escape(key)}\]", "", sanitized)
            sanitized = re.sub(
                rf"\n?\[\^{re.escape(key)}\]:.*?(?=\n\[\^|\Z)",
                "",
                sanitized,
                flags=re.DOTALL,
            )
        if keys_to_remove:
            sanitized += (
                "\n\n## 引用校验说明\n\n"
                f"以下引用因无法验证已被移除：{', '.join(sorted(keys_to_remove))}"
            )
        return sanitized, sorted(keys_to_remove)

    def _critic_notes(self, workspace: ResearchWorkspace) -> dict:
        experiment_failures = [
            record.section_key
            for record in workspace.experiment_records
            if record.status == RecordStatus.FAILED
        ]
        reference_counts = {
            "verified": len(
                [item for item in workspace.references if item.validation_state == "verified"]
            ),
            "unresolved": len(
                [item for item in workspace.references if item.validation_state == "unresolved"]
            ),
            "synthetic_or_untrusted": len(
                [
                    item
                    for item in workspace.references
                    if item.validation_state == "synthetic_or_untrusted"
                ]
            ),
        }
        return {
            "failed_sections": experiment_failures,
            "paper_completeness": workspace.paper_outline.completeness_score,
            "reference_counts": reference_counts,
        }

    async def run(self, problem) -> str:
        """Run the upgraded modular workflow."""

        work_dir = create_work_dir(problem.task_id)
        workspace_store = WorkspaceStore(work_dir)
        workspace = (
            workspace_store.create_or_load(problem.task_id, problem.ques_all)
            if self.config.resume
            else workspace_store.create(problem.task_id, problem.ques_all)
        )
        trace_recorder = TraceRecorder(work_dir)
        memory_store = ArtifactMemoryStore(settings.MEMORY_STORE_PATH)

        legacy_bridge = LegacyPipelineBridge(problem, work_dir)
        legacy_available = False
        if not self.config.use_mocks:
            legacy_available = await legacy_bridge.initialize()

        tool_registry = build_default_tool_registry(
            task_id=problem.task_id,
            code_interpreter=getattr(legacy_bridge, "code_interpreter", None),
            use_mocks=self.config.use_mocks or not legacy_available,
        )
        context = ResearchContext(
            task_id=problem.task_id,
            work_dir=work_dir,
            problem=problem,
            workspace=workspace,
            workspace_store=workspace_store,
            trace_recorder=trace_recorder,
            tool_registry=tool_registry,
            config={
                "hil_mode": self.config.hil_mode.value,
                "resume": self.config.resume,
                "use_mocks": self.config.use_mocks or not legacy_available,
            },
            memory_store=memory_store,
            services={
                "legacy_problem_parser": legacy_bridge.parse_problem if legacy_available else None,
                "legacy_route_builder": legacy_bridge.build_routes if legacy_available else None,
                "legacy_experiment_runner": legacy_bridge.run_experiments if legacy_available else None,
                "legacy_paper_writer": legacy_bridge.write_paper if legacy_available else None,
            },
        )
        skill_registry = self._build_skill_registry()
        checkpoint_manager = CheckpointManager(workspace, mode=self.config.hil_mode)

        try:
            workspace.notes["problem_request"] = problem.model_dump(mode="json")
            source_files = sorted(os.listdir(work_dir))
            ingestion = IngestionPipeline(parser=tool_registry.document_parser)
            ingested_assets = ingestion.ingest_directory(work_dir)
            workspace.notes["ingested_assets"] = [
                asset.model_dump(mode="json") for asset in ingested_assets
            ]
            for asset in ingested_assets:
                kind = ArtifactKind.OTHER
                if asset.media_type == "pdf":
                    kind = ArtifactKind.PDF
                elif asset.media_type == "image":
                    kind = ArtifactKind.IMAGE
                elif asset.media_type == "table":
                    kind = ArtifactKind.TABLE
                register_artifact(
                    workspace,
                    kind=kind,
                    path=asset.path,
                    description=f"Ingested {asset.media_type} asset",
                    metadata=asset.metadata,
                )
            context.save_workspace(status="ingested")

            if workspace.problem_summary.parsed_question_count == 0:
                context.trace(
                    stage="parse",
                    role=ResearchRole.ANALYST.value,
                    status=TraceStatus.STARTED,
                    message="Parsing problem statement",
                )
                parse_output = await skill_registry.invoke(
                    "problem_parse_skill",
                    context,
                    {"problem_text": problem.ques_all, "source_files": source_files},
                )
                workspace.problem_summary = parse_output.problem_summary
                workspace.variables = parse_output.variables
                workspace.paper_outline = parse_output.paper_outline
                context.save_workspace(status="parsed")
                context.trace(
                    stage="parse",
                    role=ResearchRole.ANALYST.value,
                    status=TraceStatus.COMPLETED,
                    output_snapshot={"questions": workspace.problem_summary.questions},
                )

            memory_hits = memory_store.retrieve(
                f"{workspace.problem_summary.title} {workspace.problem_summary.background}"
            )
            workspace.notes["memory_hits"] = [
                item.model_dump(mode="json") for item in memory_hits
            ]

            if not workspace.references:
                context.trace(
                    stage="retrieve",
                    role=ResearchRole.RETRIEVER.value,
                    status=TraceStatus.STARTED,
                    message="Retrieving literature and citations",
                )
                citation_output = await skill_registry.invoke(
                    "literature_citation_skill",
                    context,
                    {
                        "queries": self._seed_queries(workspace),
                        "claims": workspace.problem_summary.objectives[:3],
                    },
                )
                workspace.references = citation_output.references
                workspace.notes["unsupported_claims"] = citation_output.unsupported_claims
                checkpoint_manager.create(
                    checkpoint_type=CheckpointType.EVIDENCE_REVIEW,
                    title="Evidence Review",
                    details="Review retrieved references and unsupported claims.",
                    metadata={"unsupported_claims": citation_output.unsupported_claims},
                )
                context.save_workspace(status="retrieved")
                context.trace(
                    stage="retrieve",
                    role=ResearchRole.RETRIEVER.value,
                    status=TraceStatus.COMPLETED,
                    output_snapshot={"reference_count": len(workspace.references)},
                )

            if not workspace.candidate_routes:
                context.trace(
                    stage="route_select",
                    role=ResearchRole.MODELER.value,
                    status=TraceStatus.STARTED,
                    message="Selecting modeling routes",
                )
                route_output = await skill_registry.invoke(
                    "route_select_skill",
                    context,
                    {
                        "problem_summary": workspace.problem_summary.model_dump(mode="json"),
                        "memory_hits": workspace.notes.get("memory_hits", []),
                    },
                )
                workspace.candidate_routes = route_output.candidate_routes
                workspace.assumptions = route_output.assumptions
                checkpoint_manager.create(
                    checkpoint_type=CheckpointType.CANDIDATE_PLAN_REVIEW,
                    title="Candidate Plan Review",
                    details="Compare competing modeling plans before committing.",
                    metadata={
                        "route_titles": [route.title for route in workspace.candidate_routes]
                    },
                )
                checkpoint_manager.create(
                    checkpoint_type=CheckpointType.ROUTE_SELECTION,
                    title="Route Selection",
                    details="Approve the selected primary route.",
                    metadata={"selected_route_id": route_output.selected_route_id},
                )
                checkpoint_manager.create(
                    checkpoint_type=CheckpointType.ASSUMPTION_REVIEW,
                    title="Assumption Approval",
                    details="Review seeded assumptions before experiment execution.",
                    metadata={
                        "assumptions": [item.content for item in workspace.assumptions]
                    },
                )
                context.save_workspace(status="planned")
                context.trace(
                    stage="route_select",
                    role=ResearchRole.MODELER.value,
                    status=TraceStatus.COMPLETED,
                    output_snapshot={"route_count": len(workspace.candidate_routes)},
                )

            if not workspace.experiment_records:
                selected_route = self._selected_route(workspace)
                context.trace(
                    stage="experiment",
                    role=ResearchRole.CODER.value,
                    status=TraceStatus.STARTED,
                    message="Running section-level experiments",
                )
                experiment_output = await skill_registry.invoke(
                    "experiment_skill",
                    context,
                    {"selected_route": selected_route.model_dump(mode="json")},
                )
                workspace.experiment_records = experiment_output.experiment_records
                failed_sections = [
                    record.section_key
                    for record in workspace.experiment_records
                    if record.status == RecordStatus.FAILED
                ]
                if failed_sections:
                    checkpoint_manager.create(
                        checkpoint_type=CheckpointType.PARTIAL_RERUN,
                        title="Partial Rerun Review",
                        details="Some experiments failed; decide whether to rerun selected sections.",
                        metadata={"failed_sections": failed_sections},
                    )
                context.save_workspace(status="experimented")
                context.trace(
                    stage="experiment",
                    role=ResearchRole.CODER.value,
                    status=TraceStatus.COMPLETED,
                    output_snapshot={"experiment_count": len(workspace.experiment_records)},
                )

            critic_summary = self._critic_notes(workspace)
            workspace.notes["critic_summary"] = critic_summary
            context.trace(
                stage="critic",
                role=ResearchRole.CRITIC.value,
                status=TraceStatus.COMPLETED,
                message="Generated consistency and completeness review",
                output_snapshot=critic_summary,
            )
            context.save_workspace(status="critic_reviewed")

            final_markdown = workspace.notes.get("final_markdown", "")
            if not final_markdown and not self._paper_is_complete(workspace):
                context.trace(
                    stage="write",
                    role=ResearchRole.WRITER.value,
                    status=TraceStatus.STARTED,
                    message="Composing the final paper",
                )
                experiment_summaries = {
                    record.section_key: record.summary or "\n".join(record.outputs)
                    for record in workspace.experiment_records
                }
                paper_output = await skill_registry.invoke(
                    "paper_write_skill",
                    context,
                    {
                        "problem_summary": workspace.problem_summary.model_dump(mode="json"),
                        "paper_outline": workspace.paper_outline.model_dump(mode="json"),
                        "references": [
                            item.model_dump(mode="json") for item in workspace.references
                        ],
                        "experiment_summaries": experiment_summaries,
                        "assumptions": [item.content for item in workspace.assumptions],
                    },
                )
                workspace.paper_outline = paper_output.paper_outline
                final_markdown = paper_output.final_markdown
                workspace.notes["final_markdown"] = final_markdown
                workspace.notes["removed_untrusted_citations"] = (
                    paper_output.removed_untrusted_citations
                )
                export_result = tool_registry.export.export(
                    task_id=problem.task_id,
                    work_dir=work_dir,
                    markdown_text=final_markdown,
                )
                register_artifact(
                    workspace,
                    kind=ArtifactKind.MARKDOWN,
                    path=export_result.primary_path,
                    description="Final paper markdown",
                )
                for path in export_result.additional_paths:
                    register_artifact(
                        workspace,
                        kind=ArtifactKind.DOCX,
                        path=path,
                        description="Exported document",
                    )
                context.trace(
                    stage="write",
                    role=ResearchRole.WRITER.value,
                    status=TraceStatus.COMPLETED,
                    output_snapshot={"paper_completeness": workspace.paper_outline.completeness_score},
                    artifact_paths=[export_result.primary_path, *export_result.additional_paths],
                )
                context.save_workspace(status="written")

            validation = ReferenceValidator().validate_workspace(
                workspace,
                paper_text=workspace.notes.get("final_markdown", ""),
                claims=workspace.problem_summary.objectives[:3],
            )
            workspace.notes["citation_validation"] = validation.model_dump(mode="json")
            if validation.invalid_citation_keys or validation.synthetic_reference_ids:
                sanitized_text, removed_keys = self._sanitize_untrusted_citations(
                    workspace.notes.get("final_markdown", ""),
                    workspace,
                )
                workspace.notes["final_markdown"] = sanitized_text
                workspace.notes["removed_untrusted_citations"] = removed_keys
                export_result = tool_registry.export.export(
                    task_id=problem.task_id,
                    work_dir=work_dir,
                    markdown_text=sanitized_text,
                )
                context.trace(
                    stage="citation_validation",
                    role=ResearchRole.CRITIC.value,
                    status=TraceStatus.WARNING,
                    message="Citation authenticity checks surfaced issues",
                    output_snapshot=validation.model_dump(mode="json"),
                    artifact_paths=[export_result.primary_path, *export_result.additional_paths],
                )
            else:
                context.trace(
                    stage="citation_validation",
                    role=ResearchRole.CRITIC.value,
                    status=TraceStatus.COMPLETED,
                    message="Citation authenticity checks passed",
                    output_snapshot=validation.model_dump(mode="json"),
                )

            memory_store.ingest_workspace(workspace)
            register_artifact(
                workspace,
                kind=ArtifactKind.WORKSPACE,
                path=str(workspace_store.state_path),
                description="Persisted workspace state",
            )
            register_artifact(
                workspace,
                kind=ArtifactKind.TRACE,
                path=str(trace_recorder.trace_path),
                description="Structured trace log",
            )
            context.save_workspace(status="completed")
            return workspace.notes.get("final_markdown", "")
        finally:
            await legacy_bridge.close()
