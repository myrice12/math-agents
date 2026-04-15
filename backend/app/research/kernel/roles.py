"""Explicit orchestration roles."""

from enum import Enum


class ResearchRole(str, Enum):
    """Research orchestration roles."""

    ANALYST = "Analyst"
    RETRIEVER = "Retriever"
    MODELER = "Modeler"
    CODER = "Coder"
    CRITIC = "Critic"
    WRITER = "Writer"
