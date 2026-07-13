# 快速开始

本文介绍如何在本地或 Docker 中启动 Math-Agents 开发环境。所有命令均在仓库根目录（`math-agents/`）下执行，除非另有说明。

## 前置要求

| 依赖 | 版本 / 说明 |
|------|-------------|
| Python | ≥ 3.12（见 `backend/pyproject.toml`） |
| [uv](https://docs.astral.sh/uv/) | Python 包管理与虚拟环境 |
| Node.js | 建议 LTS（18+ 或 20+） |
| pnpm | 前端包管理器（`npm install -g pnpm`） |
| Docker（可选） | 用于 `docker compose` 一键部署，或仅启动 Redis |
| Redis（可选） | 部分接口依赖 Redis；本地可用 `./run-dev.sh` 自动拉起，或自行安装 |

安装 uv（若尚未安装）：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## 一键开发（推荐）

在仓库根目录执行：

```bash
chmod +x ./run-dev.sh   # 首次使用需赋予执行权限
./run-dev.sh
```

脚本会自动完成：

- 若缺少 `backend/.env.dev`，从 `backend/.env.research.example` 复制生成
- 若缺少 `frontend/.env.development`，写入默认 API / WebSocket 地址
- 按需执行 `uv sync`、`pnpm install`
- 在端口空闲时尝试通过 Docker 启动 Redis（`START_REDIS=auto`）
- 同时启动后端与前端，日志带 `[backend]` / `[frontend]` 前缀

默认访问地址：

| 服务 | 地址 |
|------|------|
| 后端 API | http://localhost:8000 |
| 前端页面 | http://localhost:5173 |

按 `Ctrl+C` 可同时停止前后端进程。

### 环境变量

可在运行前通过环境变量覆盖默认行为：

```bash
# 示例：改端口并强制启动 Redis
BACKEND_PORT=9000 FRONTEND_PORT=3000 START_REDIS=true ./run-dev.sh
```

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `BACKEND_HOST` | `0.0.0.0` | 后端监听地址 |
| `BACKEND_PORT` | `8000` | 后端端口 |
| `FRONTEND_HOST` | `0.0.0.0` | 前端监听地址 |
| `FRONTEND_PORT` | `5173` | 前端端口（Vite 默认） |
| `ENV_NAME` | `DEV` | 传入后端的 `ENV` |
| `START_REDIS` | `auto` | `auto`：端口 6379 空闲且本机有 Docker 时自动起 Redis；`true`：强制尝试；`false`：跳过 |
| `REDIS_URL` | `redis://localhost:6379/0` | 后端连接 Redis 的地址 |

## 分端启动

适合只需调试某一端、或希望分别控制进程的场景。

### 后端

```bash
cd backend
uv sync
```

若尚无环境配置文件，从示例复制（后端默认读取 `backend/.env.dev`）：

```bash
cp .env.research.example .env.dev
```

编辑 `.env.dev`，至少填写各 Agent 的 API Key 与模型配置（见下文「API Key 未配置」）。

本地直连 Redis 时，将 `REDIS_URL` 设为：

```text
REDIS_URL=redis://localhost:6379/0
```

启动开发服务器：

```bash
uv run uvicorn app.main:app --reload
```

后端默认监听 http://localhost:8000。

### 前端

```bash
cd frontend
pnpm install
```

若后端不在默认端口，可创建 `frontend/.env.development`：

```bash
cat > .env.development <<'EOF'
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
EOF
```

启动开发服务器：

```bash
pnpm dev
```

前端默认访问 http://localhost:5173。

## Docker Compose

仓库根目录提供 `docker-compose.yml`，包含三个服务：`redis`、`backend`、`frontend`。

### 准备环境文件

Compose 中后端使用 **`backend/.env.dev`**，与 `backend/.env.research.example` 用途相近但需按部署方式调整，尤其是 Redis 地址：

| 文件 | 典型 `REDIS_URL` | 用途 |
|------|------------------|------|
| `.env.research.example` | `redis://redis:6379/0` | 示例模板（面向 Compose 网络内主机名 `redis`） |
| `.env.dev` | 本地 / Compose 各自配置 | **实际加载的文件**（`run-dev.sh` 与 Compose 均使用） |

若尚无 `backend/.env.dev`，可从示例复制后按需修改：

```bash
cp backend/.env.research.example backend/.env.dev
```

在 **Docker Compose** 场景下保持 `REDIS_URL=redis://redis:6379/0`；在 **本机分端启动** 时改为 `redis://localhost:6379/0`。

前端 Compose 使用 `frontend/.env.development`；若缺失，可参考上文「分端启动」一节创建，并将地址指向后端容器映射端口（默认 `8000`）。

### 启动与停止

在仓库根目录：

```bash
docker compose up --build
```

后台运行：

```bash
docker compose up -d --build
```

停止并移除容器：

```bash
docker compose down
```

服务与端口映射：

| 服务 | 容器名 | 主机端口 |
|------|--------|----------|
| Redis | `mathmodelagent_redis` | 6379 |
| Backend | `mathmodelagent_backend` | 8000 |
| Frontend | `mathmodelagent_frontend` | 5173 |

仅启动 Redis（供本地后端使用）：

```bash
docker compose up -d redis
```

## 常见问题

### 端口已被占用

**现象**：`run-dev.sh` 报错 `port 8000 is already in use`，或前端提示 5173 被占用。

**处理**：

```bash
# 查看占用进程（macOS / Linux）
lsof -i :8000
lsof -i :5173

# 结束对应 PID，或改用其他端口
BACKEND_PORT=8001 FRONTEND_PORT=5174 ./run-dev.sh
```

使用 Docker 时，确保主机上 6379 / 8000 / 5173 未被其他服务占用。

### 缺少环境配置文件

**现象**：后端启动失败，提示找不到配置或环境变量未定义。

**处理**：

- 本地 / `run-dev.sh`：确保存在 `backend/.env.dev`
- 分端启动：执行 `cp backend/.env.research.example backend/.env.dev` 并填写密钥
- Docker Compose：确保 `backend/.env.dev` 与 `frontend/.env.development` 已准备

注意：`.env*` 文件已在 `.gitignore` 中忽略，不会随仓库提交，需自行创建。

### Redis 未启动

**现象**：部分需要会话或缓存的 API 报错、连接超时，日志中出现 Redis 连接失败。

**处理**：

```bash
# 方式一：由 run-dev.sh 自动拉起（需安装 Docker）
START_REDIS=true ./run-dev.sh

# 方式二：仅启动 Redis 容器
docker compose up -d redis

# 方式三：本机 Redis，并确认 .env.dev 中：
# REDIS_URL=redis://localhost:6379/0
```

验证 Redis 是否可达：

```bash
redis-cli -h 127.0.0.1 -p 6379 ping
# 期望返回 PONG
```

### API Key 未配置导致 LLM 调用失败

**现象**：建模任务发起后失败，日志出现认证错误、`401` / `403`，或提示 model / API key 无效。

**处理**：编辑 `backend/.env.dev`，为各角色填写可用的模型接入信息（字段以 `.env.research.example` 为准）：

```text
COORDINATOR_API_KEY=
COORDINATOR_MODEL=
COORDINATOR_BASE_URL=

MODELER_API_KEY=
MODELER_MODEL=
MODELER_BASE_URL=

CODER_API_KEY=
CODER_MODEL=
CODER_BASE_URL=

WRITER_API_KEY=
WRITER_MODEL=
WRITER_BASE_URL=
```

修改后重启后端。若仅做联调、不调用真实大模型，可查阅配置项 `USE_MOCK_TOOLS`（示例文件中默认为 `false`）。

文献检索可选配置 `OPENALEX_EMAIL`，便于 OpenAlex 识别请求来源。

---

完成上述步骤后，在浏览器打开 http://localhost:5173 即可使用前端；API 文档（若已启用）通常位于 http://localhost:8000/docs。
