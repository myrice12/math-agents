#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

BACKEND_HOST="${BACKEND_HOST:-0.0.0.0}"
BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_HOST="${FRONTEND_HOST:-0.0.0.0}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"
ENV_NAME="${ENV_NAME:-DEV}"
START_REDIS="${START_REDIS:-auto}"

BACKEND_PID=""
FRONTEND_PID=""
REDIS_STARTED_BY_SCRIPT="false"

log() {
  printf '[dev] %s\n' "$*"
}

warn() {
  printf '[dev] warning: %s\n' "$*" >&2
}

fail() {
  printf '[dev] error: %s\n' "$*" >&2
  exit 1
}

prefix_output() {
  local prefix="$1"
  awk -v prefix="[$prefix] " '{ print prefix $0; fflush(); }'
}

command_exists() {
  command -v "$1" >/dev/null 2>&1
}

port_is_open() {
  local host="$1"
  local port="$2"
  python3 - "$host" "$port" <<'PY'
import socket
import sys

host = sys.argv[1]
port = int(sys.argv[2])

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(0.5)
try:
    sock.connect((host, port))
except OSError:
    raise SystemExit(1)
finally:
    sock.close()
raise SystemExit(0)
PY
}

wait_for_port() {
  local host="$1"
  local port="$2"
  local label="$3"
  local attempts="${4:-30}"

  for ((i = 1; i <= attempts; i++)); do
    if port_is_open "$host" "$port"; then
      log "$label is ready at $host:$port"
      return 0
    fi
    sleep 1
  done

  warn "$label did not become ready on $host:$port in time"
  return 1
}

ensure_backend_env() {
  if [[ -f "$BACKEND_DIR/.env.dev" ]]; then
    return
  fi

  if [[ -f "$BACKEND_DIR/.env.research.example" ]]; then
    cp "$BACKEND_DIR/.env.research.example" "$BACKEND_DIR/.env.dev"
    log "created backend/.env.dev from backend/.env.research.example"
    return
  fi

  fail "backend/.env.dev is missing"
}

ensure_frontend_env() {
  if [[ -f "$FRONTEND_DIR/.env.development" ]]; then
    return
  fi

  cat > "$FRONTEND_DIR/.env.development" <<EOF
VITE_API_BASE_URL=http://localhost:${BACKEND_PORT}
VITE_WS_URL=ws://localhost:${BACKEND_PORT}
EOF
  log "created frontend/.env.development with localhost defaults"
}

ensure_backend_dependencies() {
  if [[ -x "$BACKEND_DIR/.venv/bin/uvicorn" ]]; then
    return
  fi

  command_exists uv || fail "backend dependencies are missing; install uv or create backend/.venv first"
  log "backend/.venv is missing, running uv sync"
  (
    cd "$BACKEND_DIR"
    uv sync
  )
}

ensure_frontend_dependencies() {
  if [[ -d "$FRONTEND_DIR/node_modules" ]]; then
    return
  fi

  if command_exists pnpm; then
    log "frontend/node_modules is missing, running pnpm install --frozen-lockfile"
    (
      cd "$FRONTEND_DIR"
      pnpm install --frozen-lockfile
    )
    return
  fi

  if command_exists npm; then
    log "frontend/node_modules is missing, running npm install"
    (
      cd "$FRONTEND_DIR"
      npm install
    )
    return
  fi

  fail "frontend dependencies are missing; install pnpm or npm first"
}

start_local_redis_if_needed() {
  if [[ "$START_REDIS" == "false" ]]; then
    warn "skipping Redis startup because START_REDIS=false"
    return
  fi

  if port_is_open "127.0.0.1" "6379"; then
    log "Redis is already available on localhost:6379"
    return
  fi

  if [[ "$START_REDIS" == "true" || "$START_REDIS" == "auto" ]]; then
    if command_exists docker; then
      if docker compose version >/dev/null 2>&1; then
        log "starting Redis with docker compose"
        (
          cd "$ROOT_DIR"
          docker compose up -d redis
        )
        REDIS_STARTED_BY_SCRIPT="true"
        wait_for_port "127.0.0.1" "6379" "Redis" 20 || true
        return
      fi

      if command_exists docker-compose; then
        log "starting Redis with docker-compose"
        (
          cd "$ROOT_DIR"
          docker-compose up -d redis
        )
        REDIS_STARTED_BY_SCRIPT="true"
        wait_for_port "127.0.0.1" "6379" "Redis" 20 || true
        return
      fi
    fi
  fi

  warn "Redis is not running on localhost:6379, and Docker Compose is unavailable; backend endpoints that need Redis may fail"
}

ensure_port_available() {
  local host="$1"
  local port="$2"
  local label="$3"

  if port_is_open "$host" "$port"; then
    fail "$label port $port is already in use on $host"
  fi
}

cleanup() {
  local exit_code="${1:-0}"

  trap - EXIT INT TERM

  if [[ -n "$BACKEND_PID" ]] && kill -0 "$BACKEND_PID" >/dev/null 2>&1; then
    kill "$BACKEND_PID" >/dev/null 2>&1 || true
    wait "$BACKEND_PID" >/dev/null 2>&1 || true
  fi

  if [[ -n "$FRONTEND_PID" ]] && kill -0 "$FRONTEND_PID" >/dev/null 2>&1; then
    kill "$FRONTEND_PID" >/dev/null 2>&1 || true
    wait "$FRONTEND_PID" >/dev/null 2>&1 || true
  fi

  if [[ "$REDIS_STARTED_BY_SCRIPT" == "true" ]]; then
    warn "Redis was started by this script and is still running in Docker"
  fi

  exit "$exit_code"
}

on_interrupt() {
  log "stopping frontend and backend"
  cleanup 0
}

start_backend() {
  local backend_runner=()

  if [[ -x "$BACKEND_DIR/.venv/bin/uvicorn" ]]; then
    backend_runner=("$BACKEND_DIR/.venv/bin/uvicorn")
  elif [[ -x "$BACKEND_DIR/.venv/bin/python" ]]; then
    backend_runner=("$BACKEND_DIR/.venv/bin/python" "-m" "uvicorn")
  elif command_exists uv; then
    backend_runner=("uv" "run" "uvicorn")
  else
    fail "could not find a backend runner"
  fi

  log "starting backend on http://localhost:${BACKEND_PORT}"
  (
    cd "$BACKEND_DIR"
    export ENV="$ENV_NAME"
    export REDIS_URL="${REDIS_URL:-redis://localhost:6379/0}"
    exec "${backend_runner[@]}" app.main:app --host "$BACKEND_HOST" --port "$BACKEND_PORT" --reload
  ) > >(prefix_output backend) 2> >(prefix_output backend >&2) &
  BACKEND_PID=$!
}

start_frontend() {
  local frontend_runner=()

  if command_exists pnpm; then
    frontend_runner=("pnpm" "dev" "--host" "$FRONTEND_HOST" "--port" "$FRONTEND_PORT")
  elif command_exists npm; then
    frontend_runner=("npm" "run" "dev" "--" "--host" "$FRONTEND_HOST" "--port" "$FRONTEND_PORT")
  else
    fail "pnpm or npm is required to start the frontend"
  fi

  log "starting frontend on http://localhost:${FRONTEND_PORT}"
  (
    cd "$FRONTEND_DIR"
    exec "${frontend_runner[@]}"
  ) > >(prefix_output frontend) 2> >(prefix_output frontend >&2) &
  FRONTEND_PID=$!
}

monitor_processes() {
  local pid=""
  local label=""
  local exit_code=0

  while true; do
    for pid in "$BACKEND_PID" "$FRONTEND_PID"; do
      if [[ -z "$pid" ]]; then
        continue
      fi

      if ! kill -0 "$pid" >/dev/null 2>&1; then
        if [[ "$pid" == "$BACKEND_PID" ]]; then
          label="backend"
        else
          label="frontend"
        fi

        wait "$pid" || exit_code=$?
        warn "$label exited with code ${exit_code}"
        cleanup "$exit_code"
      fi
    done

    sleep 1
  done
}

ensure_backend_env
ensure_frontend_env
ensure_backend_dependencies
ensure_frontend_dependencies
start_local_redis_if_needed

ensure_port_available "127.0.0.1" "$BACKEND_PORT" "backend"
ensure_port_available "127.0.0.1" "$FRONTEND_PORT" "frontend"

trap on_interrupt INT TERM
trap 'cleanup $?' EXIT

start_backend
start_frontend

wait_for_port "127.0.0.1" "$BACKEND_PORT" "backend" 20 || true
wait_for_port "127.0.0.1" "$FRONTEND_PORT" "frontend" 20 || true

log "backend:  http://localhost:${BACKEND_PORT}"
log "frontend: http://localhost:${FRONTEND_PORT}"
log "press Ctrl+C to stop both services"

monitor_processes
