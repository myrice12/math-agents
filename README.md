# Math-Agents

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-green)](https://fastapi.tiangolo.com/)
[![Vue](https://img.shields.io/badge/Frontend-Vue%203-42b883)](https://vuejs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

`Math Agents` 是为数学建模设计的模块化、可验证 Agent 系统。它通过结构化工作区（Workspace）和可恢复引擎（Kernel），将复杂建模问题转化为可追踪、可审计的研究工作流。

## 🌟 核心设计

- **结构化状态管理**：通过 `Workspace` 实时维护假设、变量、实验记录及大纲，告别冗长聊天记录。
- **可恢复执行流**：支持全阶段状态持久化，允许在任何点无缝恢复任务。
- **技能与工具解耦**：建模能力（Skills）与外部集成（Adapters）彻底分离，易于扩展与测试。
- **全链路验证**：内置引用真实性校验、Trace 追踪及自动化基准测试（Benchmark）。
- **人工在环 (HIL)**：在关键决策点（如路线选择、假设设定）支持人工审批与修正。

## 🛠 核心模块

### 1. 研究工作区 (Workspace)
- **状态持久化**：保存问题解析、变量、假设、路线及实验记录。
- **成果管理**：自动化维护论文大纲、引用库及中间产物。
- **断点恢复**：支持 `Save/Load` 机制，确保长时任务稳定性。

### 2. 技能编排 (Skills)
- **Problem Parse**：多维度问题解析与需求定义。
- **Route Selection**：建模路线搜索与多方案评估。
- **Experiment**：自动代码生成、执行与实验数据记录。
- **Writing & Citation**：结构化论文撰写与标准 BibTeX 生成。

### 3. 工具适配 (Adapters)
- **多模态解析**：高精度提取 PDF、图片及表格内容。
- **智能检索**：集成学术搜索（OpenAlex/Scholar）与 Web 搜索。
- **安全沙箱**：本地或远程（E2B）安全代码执行环境。

### 4. 验证与评测 (Eval)
- **引用校验**：自动标记虚假引用与不受支持的断言。
- **结构化 Trace**：输出 JSONL 事件流，支持全过程回溯分析。
- **基准测试**：内置建模基准集，覆盖解析完整度、代码成功率等指标。

## 🏗 系统架构

```text
backend/app/research/
├── workspace/   # 状态管理与序列化
├── kernel/      # 编排引擎与角色分工
├── skills/      # 任务技能库
├── citations/   # 引用验证与标准化
├── eval/        # 评测基线与指标运行
└── tracing/     # 结构化事件追踪
```

## 🚀 快速开始

### 后端部署
```bash
cd backend
uv sync
cp .env.research.example .env  # 配置 API Keys
uv run uvicorn app.main:app --reload
```

### 前端部署
```bash
cd frontend
pnpm install
pnpm dev
```

## 🧪 测试与验证

运行核心组件单元测试：
```bash
cd backend
python -m unittest app.tests.test_workspace_store \
                   app.tests.test_skill_registry \
                   app.tests.test_citation_validator \
                   app.tests.test_benchmark_runner
```

运行基准测试报告：
```bash
python -c 'import asyncio, json; from app.research.eval.runner import BenchmarkRunner; report = asyncio.run(BenchmarkRunner("benchmarks/starter").run()); print(json.dumps(report.model_dump(mode="json"), ensure_ascii=False, indent=2))'
```
