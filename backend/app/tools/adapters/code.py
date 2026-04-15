"""Code execution adapters."""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.tools.adapters.base import BaseCodeExecutionAdapter, CodeExecutionResult, ToolCapability

if TYPE_CHECKING:
    from app.tools.base_interpreter import BaseCodeInterpreter


class InterpreterCodeExecutionAdapter(BaseCodeExecutionAdapter):
    """Adapter that wraps the existing interpreter abstraction."""

    name = "interpreter_code_execution"
    capability = ToolCapability(
        name="code_execution", description="Existing notebook/code interpreter"
    )

    def __init__(self, interpreter: "BaseCodeInterpreter" | None = None):
        self.interpreter = interpreter

    def bind(self, interpreter: "BaseCodeInterpreter") -> "InterpreterCodeExecutionAdapter":
        """Bind an interpreter instance."""

        self.interpreter = interpreter
        return self

    def describe(self) -> ToolCapability:
        return self.capability

    async def execute(
        self,
        *,
        task_id: str,
        work_dir: str,
        section: str,
        code: str,
    ) -> CodeExecutionResult:
        if self.interpreter is None:
            raise RuntimeError("InterpreterCodeExecutionAdapter requires a bound interpreter")
        self.interpreter.add_section(section)
        stdout, error_occurred, error_message = await self.interpreter.execute_code(code)
        artifacts = await self.interpreter.get_created_images(section)
        return CodeExecutionResult(
            code=code,
            stdout=stdout,
            stderr=error_message,
            success=not error_occurred,
            artifacts=artifacts,
            raw_summary=stdout if not error_occurred else error_message,
        )
