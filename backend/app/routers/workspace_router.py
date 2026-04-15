from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel

from app.core.workflow import MathModelWorkFlow
from app.research.kernel.checkpoints import CheckpointManager, HILMode
from app.research.tracing.writer import TraceRecorder
from app.research.workspace.store import WorkspaceStore
from app.schemas.enums import CompTemplate, FormatOutPut
from app.schemas.request import Problem
from app.services.redis_manager import redis_manager

router = APIRouter(prefix="/workspace", tags=["workspace"])


class CheckpointDecisionRequest(BaseModel):
    approve: bool = True
    decision: str = ""


@router.get("/{task_id}")
async def get_workspace(task_id: str):
    store = WorkspaceStore(f"project/work_dir/{task_id}")
    workspace = store.recover()
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace.model_dump(mode="json")


@router.get("/{task_id}/trace")
async def get_trace(task_id: str):
    trace = TraceRecorder(f"project/work_dir/{task_id}")
    return [event.model_dump(mode="json") for event in trace.read_all()]


@router.post("/{task_id}/checkpoints/{checkpoint_id}")
async def resolve_checkpoint(
    task_id: str, checkpoint_id: str, request: CheckpointDecisionRequest
):
    store = WorkspaceStore(f"project/work_dir/{task_id}")
    workspace = store.recover()
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")
    manager = CheckpointManager(
        workspace,
        mode=HILMode.AUTO_APPROVE,
    )
    try:
        checkpoint = manager.resolve(
            checkpoint_id, approve=request.approve, decision=request.decision
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    store.save(workspace)
    return checkpoint.model_dump(mode="json")


@router.post("/{task_id}/resume")
async def resume_workspace(task_id: str, background_tasks: BackgroundTasks):
    store = WorkspaceStore(f"project/work_dir/{task_id}")
    workspace = store.recover()
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")

    request_payload = workspace.notes.get("problem_request", {})
    problem = Problem(
        task_id=task_id,
        ques_all=request_payload.get("ques_all", workspace.problem_summary.raw_problem),
        comp_template=CompTemplate(request_payload.get("comp_template", CompTemplate.CHINA)),
        format_output=FormatOutPut(request_payload.get("format_output", FormatOutPut.Markdown)),
    )
    await redis_manager.set(f"task_id:{task_id}", task_id)
    background_tasks.add_task(MathModelWorkFlow().execute, problem)
    return {"task_id": task_id, "status": "resuming"}
