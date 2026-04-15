"""Evaluation metrics for workspace outputs."""

from __future__ import annotations

from app.research.workspace.models import ResearchWorkspace, ValidationState


def parse_completeness(workspace: ResearchWorkspace, expected_question_count: int) -> float:
    """Score problem parsing completeness."""

    summary = workspace.problem_summary
    checks = [
        bool(summary.title),
        bool(summary.background),
        bool(summary.questions),
        summary.parsed_question_count >= expected_question_count,
    ]
    return sum(1 for item in checks if item) / len(checks)


def route_quality(workspace: ResearchWorkspace) -> float:
    """Score route coverage and validation planning."""

    if not workspace.candidate_routes:
        return 0.0
    selected = next((route for route in workspace.candidate_routes if route.selected), workspace.candidate_routes[0])
    coverage = 1.0 if all(
        key in selected.section_plans for key in workspace.problem_summary.questions
    ) else 0.5
    validation = 1.0 if selected.validation_plan else 0.4
    diversity = min(len(workspace.candidate_routes) / 2.0, 1.0)
    return round((coverage + validation + diversity) / 3.0, 4)


def code_execution_success(workspace: ResearchWorkspace) -> float:
    """Score experiment execution success."""

    if not workspace.experiment_records:
        return 0.0
    success_count = len(
        [record for record in workspace.experiment_records if record.status == "success"]
    )
    return round(success_count / len(workspace.experiment_records), 4)


def result_consistency(workspace: ResearchWorkspace) -> float:
    """Score result consistency across successful experiments."""

    successful = [record for record in workspace.experiment_records if record.status == "success"]
    if not successful:
        return 0.0
    consistent = len(
        [
            record
            for record in successful
            if record.summary or any(output for output in record.outputs)
        ]
    )
    return round(consistent / len(successful), 4)


def citation_validity(workspace: ResearchWorkspace) -> float:
    """Score verified citation ratio."""

    if not workspace.references:
        return 0.0
    valid = len(
        [
            reference
            for reference in workspace.references
            if reference.validation_state == ValidationState.VERIFIED
        ]
    )
    return round(valid / len(workspace.references), 4)


def paper_completeness(workspace: ResearchWorkspace) -> float:
    """Score section completion in the paper outline."""

    if not workspace.paper_outline.sections:
        return 0.0
    completed = len(
        [section for section in workspace.paper_outline.sections if section.content]
    )
    return round(completed / len(workspace.paper_outline.sections), 4)


def evaluate_workspace(
    workspace: ResearchWorkspace, expected_question_count: int
) -> dict[str, float]:
    """Compute all starter evaluation metrics."""

    return {
        "parse_completeness": parse_completeness(workspace, expected_question_count),
        "route_quality": route_quality(workspace),
        "code_execution_success": code_execution_success(workspace),
        "result_consistency": result_consistency(workspace),
        "citation_validity": citation_validity(workspace),
        "paper_completeness": paper_completeness(workspace),
    }
