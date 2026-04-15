"""Problem parsing skill."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

from app.research.skills.base import BaseSkill
from app.research.workspace.models import PaperOutline, PaperSection, ProblemSummary, VariableRecord


QUESTION_PATTERNS = [
    r"(问题[一二三四五六七八九十\d]+[:：])",
    r"(ques\d+[:：]?)",
    r"(question\s+\d+[:：]?)",
]


def build_default_outline(question_count: int) -> PaperOutline:
    """Build the default paper structure."""

    question_sections = [
        PaperSection(
            key=f"ques{index}",
            title=f"问题{index}模型的建立与求解",
            purpose="回答具体子问题并报告实验结果。",
        )
        for index in range(1, question_count + 1)
    ]
    return PaperOutline(
        sections=[
            PaperSection(key="firstPage", title="标题、摘要与关键词", purpose="概述问题、方法与结论。"),
            PaperSection(key="RepeatQues", title="问题重述", purpose="概括题意和目标。"),
            PaperSection(key="analysisQues", title="问题分析", purpose="说明问题类型和研究路径。"),
            PaperSection(key="modelAssumption", title="模型假设", purpose="列出并解释关键假设。"),
            PaperSection(key="symbol", title="符号说明与数据预处理", purpose="定义符号并说明数据处理。"),
            PaperSection(key="eda", title="描述性统计与EDA", purpose="进行数据探索和清洗说明。"),
            *question_sections,
            PaperSection(key="sensitivity_analysis", title="敏感性分析", purpose="验证稳健性。"),
            PaperSection(key="judge", title="模型评价", purpose="总结优缺点与推广。"),
        ]
    )


def heuristic_parse(problem_text: str) -> ProblemSummary:
    """Parse the problem statement without an LLM dependency."""

    lines = [line.strip() for line in problem_text.splitlines() if line.strip()]
    title = lines[0] if lines else "未命名数学建模问题"
    question_blocks: list[str] = []
    question_map: dict[str, str] = {}

    split_pattern = "|".join(QUESTION_PATTERNS)
    parts = re.split(split_pattern, problem_text, flags=re.IGNORECASE)
    if len(parts) > 1:
        background = parts[0].strip()
        current_label = ""
        current_content = ""
        index = 0
        for part in parts[1:]:
            if not part:
                continue
            if re.match(split_pattern, part, flags=re.IGNORECASE):
                if current_label and current_content.strip():
                    index += 1
                    question_map[f"ques{index}"] = current_content.strip()
                    question_blocks.append(current_content.strip())
                current_label = part
                current_content = ""
            else:
                current_content += f"\n{part}"
        if current_label and current_content.strip():
            index += 1
            question_map[f"ques{index}"] = current_content.strip()
            question_blocks.append(current_content.strip())
    else:
        background = problem_text.strip()
        question_map["ques1"] = problem_text.strip()
        question_blocks.append(problem_text.strip())

    return ProblemSummary(
        title=title,
        background=background,
        objectives=question_blocks,
        raw_problem=problem_text,
        questions=question_map,
        parsed_question_count=len(question_map),
    )


def heuristic_variables(problem_text: str) -> list[VariableRecord]:
    """Extract lightweight variable candidates."""

    stopwords = {"the", "and", "for", "with", "data", "model", "problem", "ques"}
    variables: list[VariableRecord] = []
    seen: set[str] = set()
    for token in re.findall(r"\b[A-Za-z]{1,3}\b", problem_text):
        lower = token.lower()
        if lower in stopwords or lower in seen:
            continue
        seen.add(lower)
        variables.append(
            VariableRecord(
                name=token,
                symbol=token,
                description="从题目文本中启发式提取的变量候选。",
                confidence=0.2,
            )
        )
        if len(variables) >= 8:
            break
    return variables


class ProblemParseSkillInput(BaseModel):
    """Input for problem parsing."""

    problem_text: str
    source_files: list[str] = Field(default_factory=list)


class ProblemParseSkillOutput(BaseModel):
    """Output of problem parsing."""

    problem_summary: ProblemSummary
    variables: list[VariableRecord] = Field(default_factory=list)
    paper_outline: PaperOutline


class ProblemParseSkill(BaseSkill[ProblemParseSkillInput, ProblemParseSkillOutput]):
    """Parse the raw problem into structured workspace state."""

    name = "problem_parse_skill"
    description = "Parse a raw mathematical modeling problem into normalized workspace state."
    instructions = "Use the coordinator agent when available, otherwise fall back to a deterministic parser."
    workflow_definition = [
        "Normalize raw problem text",
        "Identify background and sub-questions",
        "Seed variables and paper outline",
        "Persist the structured summary into the workspace",
    ]
    input_model = ProblemParseSkillInput
    output_model = ProblemParseSkillOutput

    async def invoke(
        self, context, payload: ProblemParseSkillInput
    ) -> ProblemParseSkillOutput:
        summary = heuristic_parse(payload.problem_text)
        summary.source_files = payload.source_files

        legacy_parser = context.get_service("legacy_problem_parser")
        if legacy_parser is not None:
            try:
                legacy_output = await legacy_parser(payload.problem_text)
                if legacy_output:
                    summary = ProblemSummary.model_validate(legacy_output)
                    summary.source_files = payload.source_files
            except Exception:
                pass

        output = ProblemParseSkillOutput(
            problem_summary=summary,
            variables=heuristic_variables(payload.problem_text),
            paper_outline=build_default_outline(summary.parsed_question_count or 1),
        )
        return output
