# 贡献指南

感谢参与 math-agents 开发。本文说明如何在本仓库中提交改动，并与现有架构保持一致。

## 快速上手

- 环境搭建与本地运行：见 [docs/getting-started.md](docs/getting-started.md)（即将补充）
- 架构约定与实现规则：见 [AGENTS.md](AGENTS.md)

## 架构边界摘要

本仓库以 `backend/app/research/` 模块化内核为中心。贡献时请尊重以下职责划分：

| 模块 | 路径 | 职责 |
|------|------|------|
| **Workspace（真相源）** | `backend/app/research/workspace/` | 问题状态的唯一来源；状态需可序列化、可跨运行恢复 |
| **Kernel（编排）** | `backend/app/research/kernel/` | 编排、生命周期、角色分配与 HIL 检查点 |
| **Skills** | `backend/app/research/skills/` | 可复用任务技能，带类型化输入/输出模型 |
| **Adapters** | `backend/app/tools/adapters/` | 可替换的外部集成；依赖不可用时使用 mock 或优雅降级 |
| **Eval** | `backend/app/research/eval/` | 基准 schema、指标与 runner |

**兼容性**：在未被明确替换前，请保留 `/modeling`、WebSocket 流式输出与 `project/work_dir/<task_id>/` 产物路径。优先通过模块化接口包装旧逻辑，而非直接删除。

## 提交 Pull Request 前自检

1. **运行单元测试**（在 `backend/` 目录下执行）：

   ```bash
   python -m unittest app.tests.test_common_utils app.tests.test_workspace_store app.tests.test_skill_registry app.tests.test_citation_validator app.tests.test_benchmark_metrics app.tests.test_benchmark_runner
   ```

   ```bash
   python -c 'import asyncio, json; from app.research.eval.runner import BenchmarkRunner; report = asyncio.run(BenchmarkRunner("benchmarks/starter").run()); print(json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2))'
   ```

2. **不要提交 `.env` 或密钥文件**；使用 `.env.example` / `.env.research.example` 作为模板。

3. **新增外部依赖时**，优先通过 mock adapter 接入，避免在 CI 或离线环境中引入硬依赖。

4. **重大架构改动**（例如变更 workspace 模型、替换编排流程、删除 legacy 接口）请先开 issue 或讨论，再动手实现。

5. **新核心抽象**应在 `backend/app/tests/` 下补充聚焦的单元测试；优先使用 mock adapter，不依赖外部 API。

## 文档与沟通语言

- 文档、PR 描述、commit message 均可使用**中文**或英文，团队内部以清晰为准。
- 面向用户的 README / CHANGELOG 建议保持中英文术语一致（如 workspace、kernel、skill 等保留英文专名）。

## 实现提示

- 新增能力时，先定义或更新类型化模型。
- 编排器每个主要阶段应写入 trace 事件。
- 新引用须经 citation validator 校验后才视为可信。
- 可选的生产集成缺失时，添加 mock adapter 与明确 TODO，而非阻塞开发。
