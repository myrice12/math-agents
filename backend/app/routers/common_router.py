from fastapi import APIRouter
from app.config.setting import settings
from app.research.tracing.writer import TraceRecorder
from app.research.workspace.store import WorkspaceStore
from app.utils.common_utils import get_config_template
from app.schemas.enums import CompTemplate
from app.services.redis_manager import redis_manager
from app.utils.log_util import logger

router = APIRouter()


@router.get("/")
async def root():
    return {"message": "Hello World"}


@router.get("/config")
async def config():
    return {
        "environment": settings.ENV,
        "coordinator_model": settings.COORDINATOR_MODEL,
        "modeler_model": settings.MODELER_MODEL,
        "coder_model": settings.CODER_MODEL,
        "writer_model": settings.WRITER_MODEL,
        "max_chat_turns": settings.MAX_CHAT_TURNS,
        "max_retries": settings.MAX_RETRIES,
        "CORS_ALLOW_ORIGINS": settings.CORS_ALLOW_ORIGINS,
        "orchestrator_hil_mode": settings.ORCHESTRATOR_HIL_MODE,
        "orchestrator_resume": settings.ORCHESTRATOR_RESUME,
        "use_mock_tools": settings.USE_MOCK_TOOLS,
    }


@router.get("/writer_seque")
async def get_writer_seque():
    # 返回论文顺序
    config_template: dict = get_config_template(CompTemplate.CHINA)
    return list(config_template.keys())


@router.get("/track")
async def track(task_id: str):
    # 获取任务的token使用情况
    workspace = WorkspaceStore(f"project/work_dir/{task_id}").recover()
    trace = TraceRecorder(f"project/work_dir/{task_id}").read_all()
    return {
        "workspace_status": workspace.metadata.status if workspace else "missing",
        "resume_count": workspace.metadata.resume_count if workspace else 0,
        "trace_events": [event.model_dump(mode="json") for event in trace],
        "critic_summary": workspace.notes.get("critic_summary", {}) if workspace else {},
    }


@router.get("/status")
async def get_service_status():
    """获取各个服务的状态"""
    status = {
        "backend": {"status": "running", "message": "Backend service is running"},
        "redis": {"status": "unknown", "message": "Redis connection status unknown"}
    }

    # 检查Redis连接状态
    try:
        redis_client = await redis_manager.get_client()
        await redis_client.ping()
        status["redis"] = {"status": "running", "message": "Redis connection is healthy"}
    except Exception as e:
        logger.error(f"Redis connection failed: {str(e)}")
        status["redis"] = {"status": "error", "message": f"Redis connection failed: {str(e)}"}

    return status
