"""Starter benchmark runner."""

from __future__ import annotations

import json
from pathlib import Path

from app.research.eval.dataset_schema import BenchmarkCase, BenchmarkReport
from app.research.eval.metrics import evaluate_workspace
from app.research.kernel.orchestrator import OrchestratorConfig, ResearchOrchestrator
from app.research.workspace.store import WorkspaceStore
from app.schemas.enums import CompTemplate, FormatOutPut
from app.schemas.request import Problem


class BenchmarkRunner:
    """Run deterministic starter benchmark cases."""

    def __init__(self, benchmark_dir: str):
        self.benchmark_dir = Path(benchmark_dir)

    def load_cases(self) -> list[BenchmarkCase]:
        """Load all benchmark cases from JSON files."""

        cases = []
        for path in sorted(self.benchmark_dir.glob("*.json")):
            cases.append(BenchmarkCase.model_validate_json(path.read_text(encoding="utf-8")))
        return cases

    async def run(self) -> BenchmarkReport:
        """Run all cases with the mock orchestrator."""

        report = BenchmarkReport()
        for case in self.load_cases():
            problem = Problem(
                task_id=f"benchmark-{case.case_id}",
                ques_all=case.input_problem_text,
                comp_template=CompTemplate.CHINA,
                format_output=FormatOutPut.Markdown,
            )
            orchestrator = ResearchOrchestrator(
                OrchestratorConfig(use_mocks=True, resume=False)
            )
            await orchestrator.run(problem)
            workspace = WorkspaceStore(f"project/work_dir/{problem.task_id}").load()
            metrics = evaluate_workspace(workspace, case.expected_question_count)
            report.case_results.append(
                {
                    "case_id": case.case_id,
                    "title": case.title,
                    "metrics": metrics,
                }
            )

        if report.case_results:
            metric_names = report.case_results[0]["metrics"].keys()
            report.aggregate_metrics = {
                name: round(
                    sum(case["metrics"][name] for case in report.case_results)
                    / len(report.case_results),
                    4,
                )
                for name in metric_names
            }
        return report

    async def write_report(self, output_path: str) -> BenchmarkReport:
        """Run all cases and write a report to JSON."""

        report = await self.run()
        Path(output_path).write_text(
            json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return report
