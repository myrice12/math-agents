import unittest

from app.research.citations.validator import ReferenceValidator
from app.research.workspace.models import (
    ProblemSummary,
    ReferenceRecord,
    ResearchWorkspace,
    WorkspaceMetadata,
)


class TestCitationValidator(unittest.TestCase):
    def test_validation_states_and_key_mapping(self):
        workspace = ResearchWorkspace(
            metadata=WorkspaceMetadata(task_id="task-cite", work_dir="project/work_dir/task-cite"),
            problem_summary=ProblemSummary(title="测试", raw_problem="测试"),
            references=[
                ReferenceRecord(
                    reference_id="ref-1",
                    title="A Verified Paper",
                    authors=["Alice"],
                    publication_year=2024,
                    doi="10.1000/test",
                    citation_text="Alice (2024). A Verified Paper.",
                ),
                ReferenceRecord(reference_id="ref-2", citation_text="Unknown Citation"),
            ],
        )
        validator = ReferenceValidator()
        result = validator.validate_workspace(
            workspace,
            paper_text="引用内容[^ref-1]\n\n[^ref-1]: Alice (2024). A Verified Paper.",
            claims=["A Verified Paper"],
        )
        self.assertIn("ref-1", result.valid_reference_ids)
        self.assertIn("ref-2", result.unresolved_reference_ids)
        self.assertEqual(result.invalid_citation_keys, [])


if __name__ == "__main__":
    unittest.main()
