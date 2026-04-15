import unittest

from app.research.eval.metrics import evaluate_workspace
from app.research.workspace.models import (
    CandidateRoute,
    ExperimentRecord,
    PaperOutline,
    PaperSection,
    ProblemSummary,
    RecordStatus,
    ReferenceRecord,
    ResearchWorkspace,
    ValidationState,
    WorkspaceMetadata,
)


class TestBenchmarkMetrics(unittest.TestCase):
    def test_metrics_cover_expected_dimensions(self):
        workspace = ResearchWorkspace(
            metadata=WorkspaceMetadata(task_id="task-metric", work_dir="project/work_dir/task-metric"),
            problem_summary=ProblemSummary(
                title="指标测试",
                background="背景",
                questions={"ques1": "分析", "ques2": "预测"},
                parsed_question_count=2,
            ),
            candidate_routes=[
                CandidateRoute(
                    title="Primary",
                    summary="主路线",
                    section_plans={"ques1": "分析", "ques2": "预测"},
                    validation_plan="验证",
                    selected=True,
                )
            ],
            experiment_records=[
                ExperimentRecord(
                    section_key="ques1",
                    status=RecordStatus.SUCCESS,
                    summary="实验成功",
                    outputs=["结果"],
                )
            ],
            references=[
                ReferenceRecord(
                    title="Verified Ref",
                    authors=["Alice"],
                    publication_year=2024,
                    doi="10.1000/test",
                    validation_state=ValidationState.VERIFIED,
                )
            ],
            paper_outline=PaperOutline(
                sections=[
                    PaperSection(key="ques1", title="问题一", content="内容", status=RecordStatus.SUCCESS),
                    PaperSection(key="judge", title="评价", content="", status=RecordStatus.PENDING),
                ]
            ),
        )
        metrics = evaluate_workspace(workspace, expected_question_count=2)
        self.assertIn("parse_completeness", metrics)
        self.assertIn("route_quality", metrics)
        self.assertIn("code_execution_success", metrics)
        self.assertIn("result_consistency", metrics)
        self.assertIn("citation_validity", metrics)
        self.assertIn("paper_completeness", metrics)
        self.assertGreater(metrics["parse_completeness"], 0)


if __name__ == "__main__":
    unittest.main()
