# MathModel Research Skill

Use this skill when working on the modular research kernel, workspace state, or evaluation pipeline.

## Primary workflow
1. Inspect `backend/app/research/` first and extend existing models before adding new ad-hoc state.
2. Route external integrations through `backend/app/tools/adapters/`.
3. Preserve legacy compatibility by keeping `backend/app/core/workflow.py` as the handoff into the orchestrator.
4. Add or update unit tests in `backend/app/tests/`.
5. Run the mock benchmark smoke test after major changes.

## Important files
- `backend/app/research/kernel/orchestrator.py`
- `backend/app/research/workspace/models.py`
- `backend/app/research/skills/builtin/`
- `backend/app/tools/adapters/`
- `backend/app/research/eval/`

## Guardrails
- Do not add new task state only to chat history.
- Do not bypass citation validation for new references.
- Do not require live credentials when a mock adapter can keep the flow testable.
