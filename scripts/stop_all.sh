#!/usr/bin/env sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
RUN_DIR="$ROOT_DIR/.run"
KEYDB_PORT="${KEYDB_HOST_PORT:-6380}"
BACKEND_PORT="${BACKEND_HOST_PORT:-8000}"

cd "$ROOT_DIR"

echo "[fintra] stopping frontend dev server..."
if [ -f "$RUN_DIR/frontend-dev.pid" ]; then
  PID="$(cat "$RUN_DIR/frontend-dev.pid" || true)"
  if [ -n "${PID}" ] && kill -0 "$PID" 2>/dev/null; then
    kill "$PID" 2>/dev/null || true
    sleep 1
    if kill -0 "$PID" 2>/dev/null; then
      kill -9 "$PID" 2>/dev/null || true
    fi
  fi
  rm -f "$RUN_DIR/frontend-dev.pid"
fi

# Fallback cleanup if pid file was lost.
pkill -f "vite --host 0.0.0.0" 2>/dev/null || true

echo "[fintra] stopping docker compose stack..."
KEYDB_HOST_PORT="$KEYDB_PORT" BACKEND_HOST_PORT="$BACKEND_PORT" docker compose down

echo "[fintra] stopped"
