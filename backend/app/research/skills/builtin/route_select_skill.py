"""Route selection skill."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.research.memory.artifact_store import MemoryItem
from app.research.skills.base import BaseSkill
from app.research.workspace.models import AssumptionRecord, CandidateRoute, ProblemSummary


def choose_model_strategy(question: str) -> str:
    """Map question keywords to modeling strategies."""

    text = question.lower()
    if "预测" in question or "forecast" in text or "time series" in text:
        return "采用时间序列或回归预测路径，先建立可解释基线，再视效果升级。"
    if "评价" in question or "排序" in question or "decision" in text:
        return "采用评价决策路径，优先考虑AHP/熵权/TOPSIS等可解释方法。"
    if "优化" in question or "最优" in question or "optimiz" in text:
        return "采用优化路径，先抽象目标函数和约束，再选择规划或启发式算法。"
    if "分类" in question or "聚类" in question or "classif" in text:
        return "采用分类聚类路径，先构造特征，再选监督或无监督模型。"
    return "采用稳健的统计建模路径，先做EDA和基线分析，再扩展到适配模型。"


class RouteSelectSkillInput(BaseModel):
    """Input for route selection."""

    problem_summary: ProblemSummary
    memory_hits: list[MemoryItem] = Field(default_factory=list)


class RouteSelectSkillOutput(BaseModel):
    """Output for route selection."""

    candidate_routes: list[CandidateRoute]
    selected_route_id: str
    assumptions: list[AssumptionRecord]


class RouteSelectSkill(BaseSkill[RouteSelectSkillInput, RouteSelectSkillOutput]):
    """Create candidate modeling routes and select a preferred one."""

    name = "route_select_skill"
    description = "Propose and score candidate modeling routes."
    instructions = "Prefer the modeler agent when available, otherwise generate deterministic routes from question keywords."
    workflow_definition = [
        "Summarize sub-question modeling needs",
        "Generate multiple candidate routes",
        "Score routes with simplicity, coverage, and validation",
        "Seed initial assumptions for review",
    ]
    input_model = RouteSelectSkillInput
    output_model = RouteSelectSkillOutput

    async def invoke(
        self, context, payload: RouteSelectSkillInput
    ) -> RouteSelectSkillOutput:
        section_plans = {
            key: choose_model_strategy(question)
            for key, question in payload.problem_summary.questions.items()
        }
        section_plans["eda"] = "先做数据清洗、缺失值/异常值分析、相关性探索和基础可视化。"
        section_plans["sensitivity_analysis"] = "对关键参数做扰动实验，检查结论稳健性。"

        candidate_routes = [
            CandidateRoute(
                title="Primary Evidence-Driven Route",
                summary="基于问题类型匹配建模方法，优先保证可验证性、可解释性和论文完成度。",
                section_plans=section_plans,
                advantages=["覆盖所有子问题", "便于验证和写作", "与现有工作流兼容"],
                risks=["可能偏保守", "需要额外证据来支撑路线选择"],
                validation_plan="通过代码运行成功率、结果一致性和敏感性分析验证路线。",
                score=0.82,
                selected=True,
                source="deterministic",
            ),
            CandidateRoute(
                title="Conservative Baseline Route",
                summary="优先使用简单统计与规则化方法，确保在有限时间内交付稳定结果。",
                section_plans={
                    key: "优先采用简单基线模型，必要时再增加复杂度。"
                    for key in section_plans
                },
                advantages=["风险较低", "实现和调试成本小"],
                risks=["创新性较弱", "复杂问题可能拟合不足"],
                validation_plan="使用基线对比和误差指标验证是否需要升级模型。",
                score=0.65,
                selected=False,
                source="deterministic",
            ),
        ]

        legacy_route_builder = context.get_service("legacy_route_builder")
        if legacy_route_builder is not None:
            try:
                built = await legacy_route_builder(payload.problem_summary.questions)
                if built:
                    candidate_routes[0].section_plans.update(built)
                    candidate_routes[0].source = "legacy_modeler"
                    candidate_routes[0].summary = "基于现有建模手输出构建的主路线。"
                    candidate_routes[0].score = 0.9
            except Exception:
                pass

        memory_notes = [
            memory.text[:120]
            for memory in payload.memory_hits
            if memory.category in {"route", "failed_experiment"}
        ]
        if memory_notes:
            candidate_routes[0].advantages.append("参考了历史任务中的可复用路线经验。")
            candidate_routes[1].risks.append(f"历史记忆提示的风险: {' | '.join(memory_notes[:2])}")

        assumptions = [
            AssumptionRecord(content="题目提供的数据真实可靠，且能代表研究对象的主要特征。", rationale="数学建模竞赛通常默认附件数据可用。"),
            AssumptionRecord(content="未明确给出的外部冲击因素在建模周期内保持稳定。", rationale="便于将问题约化为可求解的结构化模型。"),
            AssumptionRecord(content="数据预处理不会改变总体规律，只用于消除明显异常与缺失。", rationale="保证实验结果具有统计解释性。"),
        ]

        selected_route = next(route for route in candidate_routes if route.selected)
        return RouteSelectSkillOutput(
            candidate_routes=candidate_routes,
            selected_route_id=selected_route.route_id,
            assumptions=assumptions,
        )
