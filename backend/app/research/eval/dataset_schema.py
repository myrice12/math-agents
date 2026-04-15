"""Benchmark dataset schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class BenchmarkCase(BaseModel):
    """A starter benchmark case."""

    case_id: str
    title: str
    input_problem_text: str
    expected_question_count: int = 1
    tags: list[str] = Field(default_factory=list)


class BenchmarkReport(BaseModel):
    """Aggregate benchmark report."""

    case_results: list[dict] = Field(default_factory=list)
    aggregate_metrics: dict[str, float] = Field(default_factory=dict)
