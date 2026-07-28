#!/usr/bin/env sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
RUN_DIR="$ROOT_DIR/.run"
KEYDB_PORT="${KEYDB_HOST_PORT:-6380}"
BACKEND_PORT="${BACKEND_HOST_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"

mkdir -p "$RUN_DIR"

cd "$ROOT_DIR"
echo "[fintra] starting docker compose stack (backend/postgres/keydb)..."
KEYDB_HOST_PORT="$KEYDB_PORT" BACKEND_HOST_PORT="$BACKEND_PORT" docker compose up -d --build

echo "[fintra] waiting for backend readiness on :$BACKEND_PORT ..."
for _ in $(seq 1 60); do
  if curl -fsS "http://localhost:${BACKEND_PORT}/ready" >/dev/null 2>&1; then
    echo "[fintra] backend is ready"
    break
  fi
  sleep 1

done

if ! curl -fsS "http://localhost:${BACKEND_PORT}/ready" >/dev/null 2>&1; then
  echo "[fintra] backend did not become ready in time"
  exit 1
fi

if [ -f "$RUN_DIR/frontend-dev.pid" ]; then
  OLD_PID="$(cat "$RUN_DIR/frontend-dev.pid" || true)"
  if [ -n "${OLD_PID}" ] && kill -0 "$OLD_PID" 2>/dev/null; then
    echo "[fintra] frontend dev server already running (pid=$OLD_PID)"
  else
    rm -f "$RUN_DIR/frontend-dev.pid"
  fi
fi

if [ ! -f "$RUN_DIR/frontend-dev.pid" ]; then
  echo "[fintra] starting frontend dev server on :$FRONTEND_PORT ..."
  (
    cd "$ROOT_DIR/apps/frontend"
    nohup npm run dev -- --host 0.0.0.0 --port "$FRONTEND_PORT" >"$RUN_DIR/frontend-dev.log" 2>&1 &
    echo $! >"$RUN_DIR/frontend-dev.pid"
  )
fi

echo "[fintra] done"
echo "  backend:  http://localhost:${BACKEND_PORT}"
echo "  frontend: http://localhost:${FRONTEND_PORT}"
echo "  frontend log: $RUN_DIR/frontend-dev.log"
