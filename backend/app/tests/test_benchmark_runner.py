import asyncio
import tempfile
import unittest
from pathlib import Path

from app.research.eval.runner import BenchmarkRunner


class TestBenchmarkRunner(unittest.TestCase):
    def test_runner_executes_starter_case(self):
        async def run_case():
            with tempfile.TemporaryDirectory() as temp_dir:
                benchmark_dir = Path(temp_dir) / "benchmarks"
                benchmark_dir.mkdir(parents=True, exist_ok=True)
                (benchmark_dir / "case.json").write_text(
                    """
                    {
                      "case_id": "mini-001",
                      "title": "最小案例",
                      "input_problem_text": "最小案例\\n问题一：分析样本。",
                      "expected_question_count": 1
                    }
                    """,
                    encoding="utf-8",
                )
                report = await BenchmarkRunner(str(benchmark_dir)).run()
                self.assertEqual(len(report.case_results), 1)
                self.assertIn("parse_completeness", report.case_results[0]["metrics"])

        asyncio.run(run_case())


if __name__ == "__main__":
    unittest.main()
