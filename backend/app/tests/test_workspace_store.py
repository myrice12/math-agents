import os
import tempfile
import unittest

from app.research.workspace.models import ProblemSummary
from app.research.workspace.store import WorkspaceStore


class TestWorkspaceStore(unittest.TestCase):
    def test_save_load_and_resume(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            store = WorkspaceStore(temp_dir)
            workspace = store.create("task-1", raw_problem="问题一：测试")
            workspace.problem_summary = ProblemSummary(
                title="测试问题", raw_problem="问题一：测试", parsed_question_count=1
            )
            store.save(workspace)

            loaded = store.load()
            self.assertEqual(loaded.problem_summary.title, "测试问题")

            resumed = store.create_or_load("task-1", raw_problem="问题一：测试")
            self.assertGreaterEqual(resumed.metadata.resume_count, 1)
            self.assertTrue(os.path.exists(store.state_path))


if __name__ == "__main__":
    unittest.main()
