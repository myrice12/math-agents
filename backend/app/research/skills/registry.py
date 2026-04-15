"""Skill registry with validated invocation."""

from __future__ import annotations

from pydantic import BaseModel

from app.research.skills.base import BaseSkill


class SkillRegistry:
    """Registry for modular task-specific skills."""

    def __init__(self):
        self._skills: dict[str, BaseSkill] = {}

    def register(self, skill: BaseSkill) -> None:
        self._skills[skill.name] = skill

    def get(self, name: str) -> BaseSkill:
        if name not in self._skills:
            raise KeyError(f"Skill '{name}' is not registered")
        return self._skills[name]

    async def invoke(self, name: str, context, payload: BaseModel | dict) -> BaseModel:
        skill = self.get(name)
        if isinstance(payload, dict):
            payload = skill.input_model.model_validate(payload)
        return await skill.invoke(context, payload)

    def names(self) -> list[str]:
        return sorted(self._skills.keys())
