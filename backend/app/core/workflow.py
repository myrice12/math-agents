from app.config.setting import settings
from app.research.kernel.checkpoints import HILMode
from app.research.kernel.orchestrator import OrchestratorConfig, ResearchOrchestrator


class WorkFlow:
    def __init__(self):
        pass

    async def execute(self, problem):
        raise NotImplementedError


class MathModelWorkFlow(WorkFlow):
    async def execute(self, problem):
        orchestrator = ResearchOrchestrator(
            OrchestratorConfig(
                hil_mode=HILMode(settings.ORCHESTRATOR_HIL_MODE),
                resume=settings.ORCHESTRATOR_RESUME,
                use_mocks=settings.USE_MOCK_TOOLS,
            )
        )
        return await orchestrator.run(problem)
