#!/usr/bin/env bash

set -euo pipefail

kill_by_port() {
  local port="$1"
  local pids
  pids="$(lsof -t -iTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
  if [[ -z "$pids" ]]; then
    return
  fi

  for pid in $pids; do
    kill -TERM "$pid" 2>/dev/null || true
  done

  sleep 0.5

  for pid in $pids; do
    if kill -0 "$pid" 2>/dev/null; then
      kill -KILL "$pid" 2>/dev/null || true
    fi
  done
}

# Kill known Fintra service ports.
kill_by_port 4000
kill_by_port 5173

# Kill lingering Fintra dev processes if any remain.
pkill -f "uvicorn fintra_backend.api.main:app" 2>/dev/null || true
pkill -f "vite --config apps/frontend/vite.config.ts" 2>/dev/null || true
pkill -f "npm run dev:api" 2>/dev/null || true
pkill -f "npm run dev:web" 2>/dev/null || true

echo "Fintra dev processes stopped (if any were running)."
