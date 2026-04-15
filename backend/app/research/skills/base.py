"""Base skill abstraction."""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel


InputModelT = TypeVar("InputModelT", bound=BaseModel)
OutputModelT = TypeVar("OutputModelT", bound=BaseModel)


class BaseSkill(Generic[InputModelT, OutputModelT]):
    """Base class for repo-local reusable skills."""

    name: str = "base_skill"
    description: str = ""
    instructions: str = ""
    workflow_definition: list[str] = []
    input_model: type[InputModelT]
    output_model: type[OutputModelT]

    async def invoke(self, context, payload: InputModelT) -> OutputModelT:
        """Run the skill."""

        raise NotImplementedError

