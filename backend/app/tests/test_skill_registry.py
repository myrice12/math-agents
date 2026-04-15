import asyncio
import tempfile
import unittest

from app.research.kernel.context import ResearchContext
from app.research.skills.builtin import ProblemParseSkill, RouteSelectSkill
from app.research.skills.registry import SkillRegistry
from app.research.tracing.writer import TraceRecorder
from app.research.workspace.store import WorkspaceStore
from app.tools.adapters.factory import build_default_tool_registry


class DummyProblem:
    def __init__(self, task_id, ques_all):
        self.task_id = task_id
        self.ques_all = ques_all

    def model_dump(self, mode="json"):
        return {"task_id": self.task_id, "ques_all": self.ques_all}


class TestSkillRegistry(unittest.TestCase):
    def test_problem_parse_and_route_select(self):
        async def run_case():
            with tempfile.TemporaryDirectory() as temp_dir:
                store = WorkspaceStore(temp_dir)
                workspace = store.create("task-skill", "背景\n问题一：分析A\n问题二：预测B")
                context = ResearchContext(
                    task_id="task-skill",
                    work_dir=temp_dir,
                    problem=DummyProblem("task-skill", "背景\n问题一：分析A\n问题二：预测B"),
                    workspace=workspace,
                    workspace_store=store,
                    trace_recorder=TraceRecorder(temp_dir),
                    tool_registry=build_default_tool_registry(
                        task_id="task-skill", use_mocks=True
                    ),
                )
                registry = SkillRegistry()
                registry.register(ProblemParseSkill())
                registry.register(RouteSelectSkill())

                parsed = await registry.invoke(
                    "problem_parse_skill",
                    context,
                    {"problem_text": context.problem.ques_all, "source_files": []},
                )
                self.assertGreaterEqual(parsed.problem_summary.parsed_question_count, 1)

                route = await registry.invoke(
                    "route_select_skill",
                    context,
                    {"problem_summary": parsed.problem_summary.model_dump(mode="json")},
                )
                self.assertGreaterEqual(len(route.candidate_routes), 2)
                self.assertTrue(any(item.selected for item in route.candidate_routes))

        asyncio.run(run_case())


if __name__ == "__main__":
    unittest.main()
