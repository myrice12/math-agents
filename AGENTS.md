# AGENTS.md

## Scope
- This repository is now centered on the `backend/app/research/` kernel, not only the legacy demo workflow.
- Prefer extending the modular kernel, workspace, skills, adapters, evals, and checkpoints instead of adding new logic directly into old agent classes.

## Architectural Rules
- `backend/app/research/workspace/` is the source of truth for problem state.
- `backend/app/research/kernel/` owns orchestration, lifecycle, roles, and HIL checkpoints.
- `backend/app/research/skills/` owns reusable task skills with typed input/output models.
- `backend/app/tools/adapters/` owns replaceable integrations. Use mocks or graceful fallbacks when live dependencies are unavailable.
- `backend/app/research/eval/` owns benchmark schemas, metrics, and runners.

## Compatibility Rules
- Preserve `/modeling`, WebSocket streaming, and `project/work_dir/<task_id>/` outputs unless a change explicitly replaces them.
- Favor wrapping legacy behavior behind modular interfaces instead of deleting it immediately.
- Keep workspace state serializable and recoverable across runs.

## Testing Rules
- Add focused unit tests for new core abstractions in `backend/app/tests/`.
- Prefer tests that run with mock adapters and do not require external APIs.
- Before concluding major changes, run:
  - `python -m unittest app.tests.test_common_utils app.tests.test_workspace_store app.tests.test_skill_registry app.tests.test_citation_validator app.tests.test_benchmark_metrics app.tests.test_benchmark_runner`
  - `python -c 'import asyncio, json; from app.research.eval.runner import BenchmarkRunner; report = asyncio.run(BenchmarkRunner("benchmarks/starter").run()); print(json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2))'`

## Implementation Guidance
- When adding capabilities, first define or update typed models.
- Add trace events for every major orchestrator stage.
- New citations must flow through the validator before being considered trusted.
- New retrieval or multimodal features should plug into the existing workspace and tool adapter interfaces.

## Offline-Friendly Development
- If a production integration is missing, add a mock adapter plus clear TODOs instead of blocking.
- Avoid introducing hard import-time dependencies for optional packages.
