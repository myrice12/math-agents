# Math-Agents

为数学建模设计的模块化、可验证 Agent 系统——以结构化工作区（Workspace）与可恢复引擎（Kernel）为核心，将复杂建模问题转化为可追踪、可审计的研究工作流。

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-green)](https://fastapi.tiangolo.com/)
[![Vue](https://img.shields.io/badge/Frontend-Vue%203-42b883)](https://vuejs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

## 这是什么 / 不是什么

**这是什么**

- 面向个人学习与实验的数学建模研究工作流，强调模块化、可验证与可恢复。
- 双栈仓库：FastAPI 后端 + Vue 3 前端，围绕 `backend/app/research/` 内核组织代码。
- 适合探索 Agent 编排、技能拆分、引用校验、基准评测等研究型能力。

**不是什么**

- 不是竞赛代写或一键交卷工具；不承诺可直接用于正式竞赛提交。
- 不是生产级 SaaS 或多租户服务平台；默认面向本地 / 单机开发环境。
- 不替代严谨的数学建模方法论；人工审阅与领域判断仍是必要环节。

## 核心能力

| 模块 | 说明 |
|------|------|
| **Workspace** | 结构化维护问题解析、变量、假设、路线、实验记录与论文大纲；支持序列化与断点恢复。 |
| **Skills** | 可复用任务技能（解析、路线选择、实验、写作与引用等），输入输出均有类型约束。 |
| **Adapters** | 外部能力适配层（解析、检索、代码执行、导出等），与技能逻辑解耦，便于 Mock 与替换。 |
| **Eval / Trace** | 引用真实性校验、JSONL 结构化事件流、内置 Benchmark 与指标报告。 |
| **HIL** | 人工在环：在路线选择、假设设定等关键节点支持审批、修正与恢复执行。 |

## 仓库结构

```text
math-agents/
├── backend/                 # FastAPI 后端；研究内核、API、工具适配与测试
│   ├── app/research/      # Workspace / Kernel / Skills / Eval / Tracing
│   ├── app/tools/         # 解释器与 Adapter 集成
│   ├── benchmarks/        # 基准用例与评测数据
│   └── .env.research.example
├── frontend/                # Vue 3 + Vite 前端
├── docker-compose.yml       # Redis + 后端 + 前端容器编排
├── run-dev.sh               # 本地一键开发启动脚本（推荐）
├── AGENTS.md                # 贡献者与 Agent 实现约定
├── CONTRIBUTING.md          # 贡献指南
├── CHANGELOG.md             # 版本变更记录
├── LICENSE                  # MIT 许可
├── docs/
│   └── getting-started.md   # 详细安装、配置与排障
└── .codex/skills/           # Codex 技能定义（如 mathmodel-research）
```

## 快速开始

### 推荐：一键开发

在仓库根目录执行：

```bash
chmod +x ./run-dev.sh   # 首次使用
./run-dev.sh
```

脚本会自动同步依赖、按需拉起 Redis，并同时启动后端（默认 `http://localhost:8000`）与前端（默认 `http://localhost:5173`）。

### 备选：分端启动

**后端**

```bash
cd backend
uv sync
cp .env.research.example .env.dev   # 后端实际读取 .env.dev
uv run uvicorn app.main:app --reload
```

**前端**

```bash
cd frontend
pnpm install
pnpm dev
```

### 环境文件说明

后端加载的环境文件为 **`backend/.env.dev`**（非 `.env`）。若文件不存在，可从 `backend/.env.research.example` 复制后按需修改。`run-dev.sh` 会在缺失时自动完成复制。

更完整的依赖说明、Docker Compose、端口与排障，见 [docs/getting-started.md](./docs/getting-started.md)。

## 配置

在 `backend/.env.dev` 中配置接入信息，**请勿将真实密钥提交到仓库**。主要类目如下：

| 类目 | 环境变量（示例） | 用途 |
|------|------------------|------|
| 编排控制 | `ORCHESTRATOR_HIL_MODE`、`ORCHESTRATOR_RESUME`、`USE_MOCK_TOOLS` | HIL 模式、断点恢复、Mock 工具开关 |
| Coordinator | `COORDINATOR_API_KEY`、`COORDINATOR_MODEL`、`COORDINATOR_BASE_URL` | 协调与任务编排 |
| Modeler | `MODELER_API_KEY`、`MODELER_MODEL`、`MODELER_BASE_URL` | 建模与方案设计 |
| Coder | `CODER_API_KEY`、`CODER_MODEL`、`CODER_BASE_URL` | 代码生成与实验执行 |
| Writer | `WRITER_API_KEY`、`WRITER_MODEL`、`WRITER_BASE_URL` | 论文撰写与润色 |
| 文献检索 | `OPENALEX_EMAIL` | OpenAlex 请求标识（可选） |
| 运行时 | `REDIS_URL`、`MAX_CHAT_TURNS`、`LOG_LEVEL` 等 | 缓存、轮次上限与日志 |

字段完整列表以 `backend/.env.research.example` 为准。分环境取值、Redis 地址与常见问题，见 [docs/getting-started.md](./docs/getting-started.md)。

## 测试

核心单元测试（与 [AGENTS.md](./AGENTS.md) 对齐，在 `backend/` 目录执行）：

```bash
cd backend
python -m unittest app.tests.test_common_utils \
                   app.tests.test_workspace_store \
                   app.tests.test_skill_registry \
                   app.tests.test_citation_validator \
                   app.tests.test_benchmark_metrics \
                   app.tests.test_benchmark_runner
```

基准评测报告示例：

```bash
cd backend
python -c 'import asyncio, json; from app.research.eval.runner import BenchmarkRunner; report = asyncio.run(BenchmarkRunner("benchmarks/starter").run()); print(json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2))'
```

测试优先使用 Mock Adapter，不依赖外部 API 即可完成主要回归。

## 架构一览

研究内核位于 `backend/app/research/`，按职责分层：

```text
backend/app/research/
├── workspace/   # 问题状态、产物与序列化（单一事实来源）
├── kernel/      # 编排引擎、生命周期、角色分工与 HIL 检查点
├── skills/      # 可复用任务技能与注册表
├── citations/   # 引用标准化与真实性校验
├── eval/        # 基准 schema、指标与 BenchmarkRunner
└── tracing/     # 结构化 Trace 事件写入
```

外部集成通过 `backend/app/tools/adapters/` 接入；遗留 `/modeling` 接口与 WebSocket 流式输出在兼容期内继续保留。

## 路线图

| 阶段 | 主题 | 目标 |
|------|------|------|
| **0** | 开源门面（本期） | 统一文档、启动脚本、仓库结构与对外说明，降低上手成本。 |
| **1** | Research Kernel 收敛 | 强化编排、检查点与 Workspace 一致性，减少遗留路径分叉。 |
| **2** | Skills / Adapters 规范化 | 统一技能与适配器契约，完善 Mock 与离线开发体验。 |
| **3** | Eval / Trace 产品化 | 可复现基准、可视化 Trace 与质量门禁。 |
| **4** | 前端工作流对齐 | 前端交互与研究内核阶段、HIL 节点一一对应。 |

## 贡献 / 变更 / 许可

- 贡献流程与代码约定：[CONTRIBUTING.md](./CONTRIBUTING.md)、[AGENTS.md](./AGENTS.md)
- 版本与变更记录：[CHANGELOG.md](./CHANGELOG.md)
- 开源许可：[LICENSE](./LICENSE)（MIT）
