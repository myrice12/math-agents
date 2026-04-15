"""Structured, persisted problem-level workspace models."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 form."""

    return datetime.now(timezone.utc).isoformat()


class ValidationState(str, Enum):
    """Reference verification status."""

    VERIFIED = "verified"
    UNRESOLVED = "unresolved"
    SYNTHETIC_OR_UNTRUSTED = "synthetic_or_untrusted"


class ArtifactKind(str, Enum):
    """Workspace artifact types."""

    NOTEBOOK = "notebook"
    MARKDOWN = "markdown"
    DOCX = "docx"
    TRACE = "trace"
    DATASET = "dataset"
    IMAGE = "image"
    PDF = "pdf"
    TABLE = "table"
    CHECKPOINT = "checkpoint"
    WORKSPACE = "workspace"
    OTHER = "other"


class RecordStatus(str, Enum):
    """Lifecycle status for experiments and sections."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class CheckpointType(str, Enum):
    """Human-in-the-loop checkpoint kinds."""

    ROUTE_SELECTION = "route_selection"
    ASSUMPTION_REVIEW = "assumption_review"
    CANDIDATE_PLAN_REVIEW = "candidate_plan_review"
    PARTIAL_RERUN = "partial_rerun"
    EVIDENCE_REVIEW = "evidence_review"


class CheckpointStatus(str, Enum):
    """Human-in-the-loop checkpoint status."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    AUTO_APPROVED = "auto_approved"


class WorkspaceMetadata(BaseModel):
    """Top-level metadata for a persisted workspace."""

    task_id: str
    work_dir: str
    version: str = "2.0.0"
    status: str = "initialized"
    created_at: str = Field(default_factory=utc_now_iso)
    updated_at: str = Field(default_factory=utc_now_iso)
    resume_count: int = 0


class ProblemSummary(BaseModel):
    """Normalized problem statement summary."""

    title: str = ""
    background: str = ""
    objectives: list[str] = Field(default_factory=list)
    raw_problem: str = ""
    questions: dict[str, str] = Field(default_factory=dict)
    source_files: list[str] = Field(default_factory=list)
    parsed_question_count: int = 0


class VariableRecord(BaseModel):
    """Workspace variable definition."""

    name: str
    symbol: str = ""
    description: str = ""
    unit: str = ""
    source: str = "heuristic"
    confidence: float = 0.0


class AssumptionRecord(BaseModel):
    """Problem assumption with review status."""

    assumption_id: str = Field(default_factory=lambda: str(uuid4()))
    content: str
    rationale: str = ""
    source: str = "heuristic"
    status: CheckpointStatus = CheckpointStatus.PENDING


class CandidateRoute(BaseModel):
    """A modeling route proposed by the system."""

    route_id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    summary: str
    section_plans: dict[str, str] = Field(default_factory=dict)
    advantages: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    validation_plan: str = ""
    score: float = 0.0
    selected: bool = False
    source: str = "heuristic"
    evidence_reference_ids: list[str] = Field(default_factory=list)


class ExperimentRecord(BaseModel):
    """Structured record for an experiment or code run."""

    experiment_id: str = Field(default_factory=lambda: str(uuid4()))
    section_key: str
    route_id: str = ""
    status: RecordStatus = RecordStatus.PENDING
    prompt: str = ""
    code: str = ""
    summary: str = ""
    outputs: list[str] = Field(default_factory=list)
    created_artifacts: list[str] = Field(default_factory=list)
    error_message: str = ""
    consistency_notes: list[str] = Field(default_factory=list)
    started_at: str = Field(default_factory=utc_now_iso)
    finished_at: str = ""


class ReferenceRecord(BaseModel):
    """Reference and verification state."""

    reference_id: str = Field(default_factory=lambda: str(uuid4()))
    title: str = ""
    authors: list[str] = Field(default_factory=list)
    publication_year: int | None = None
    doi: str = ""
    url: str = ""
    source_query: str = ""
    source_adapter: str = ""
    citation_text: str = ""
    validation_state: ValidationState = ValidationState.UNRESOLVED
    evidence: list[str] = Field(default_factory=list)
    supported_claims: list[str] = Field(default_factory=list)
    bibtex: str = ""


class PaperSection(BaseModel):
    """A paper section in the outline and final output."""

    key: str
    title: str
    purpose: str = ""
    content: str = ""
    status: RecordStatus = RecordStatus.PENDING
    citation_reference_ids: list[str] = Field(default_factory=list)
    experiment_ids: list[str] = Field(default_factory=list)


class PaperOutline(BaseModel):
    """Target paper structure and generation status."""

    sections: list[PaperSection] = Field(default_factory=list)
    completeness_score: float = 0.0


class CheckpointRecord(BaseModel):
    """A persisted HIL checkpoint."""

    checkpoint_id: str = Field(default_factory=lambda: str(uuid4()))
    checkpoint_type: CheckpointType
    title: str
    details: str = ""
    status: CheckpointStatus = CheckpointStatus.PENDING
    decision: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=utc_now_iso)
    resolved_at: str = ""


class ArtifactRecord(BaseModel):
    """A saved artifact associated with the workspace."""

    artifact_id: str = Field(default_factory=lambda: str(uuid4()))
    kind: ArtifactKind
    path: str
    description: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=utc_now_iso)


class ResearchWorkspace(BaseModel):
    """The full structured state for one modeling problem."""

    metadata: WorkspaceMetadata
    problem_summary: ProblemSummary = Field(default_factory=ProblemSummary)
    variables: list[VariableRecord] = Field(default_factory=list)
    assumptions: list[AssumptionRecord] = Field(default_factory=list)
    candidate_routes: list[CandidateRoute] = Field(default_factory=list)
    experiment_records: list[ExperimentRecord] = Field(default_factory=list)
    references: list[ReferenceRecord] = Field(default_factory=list)
    paper_outline: PaperOutline = Field(default_factory=PaperOutline)
    checkpoints: list[CheckpointRecord] = Field(default_factory=list)
    artifacts: list[ArtifactRecord] = Field(default_factory=list)
    notes: dict[str, Any] = Field(default_factory=dict)

    def touch(self, status: str | None = None) -> None:
        """Update last-modified metadata."""

        self.metadata.updated_at = utc_now_iso()
        if status is not None:
            self.metadata.status = status

