#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
API_LOG_PREFIX="[api]"
WEB_LOG_PREFIX="[web]"

cleanup() {
  if [[ -n "${API_PID:-}" ]] && kill -0 "$API_PID" 2>/dev/null; then
    kill -TERM -- "-$API_PID" 2>/dev/null || true
  fi

  if [[ -n "${WEB_PID:-}" ]] && kill -0 "$WEB_PID" 2>/dev/null; then
    kill -TERM -- "-$WEB_PID" 2>/dev/null || true
  fi

  sleep 0.8

  if [[ -n "${API_PID:-}" ]] && kill -0 "$API_PID" 2>/dev/null; then
    kill -KILL -- "-$API_PID" 2>/dev/null || true
  fi

  if [[ -n "${WEB_PID:-}" ]] && kill -0 "$WEB_PID" 2>/dev/null; then
    kill -KILL -- "-$WEB_PID" 2>/dev/null || true
  fi

  wait "$API_PID" "$WEB_PID" 2>/dev/null || true
}

trap cleanup EXIT INT TERM

echo "Starting Fintra backend and frontend..."
echo "Backend URL: http://localhost:4000"
echo "Frontend URL: http://localhost:5173"

setsid bash -c "cd '$ROOT_DIR' && npm run dev:api 2>&1 | sed 's/^/${API_LOG_PREFIX} /'" &
API_PID=$!

setsid bash -c "cd '$ROOT_DIR' && npm run dev:web 2>&1 | sed 's/^/${WEB_LOG_PREFIX} /'" &
WEB_PID=$!

wait -n "$API_PID" "$WEB_PID"
echo "One service exited. Stopping the other..."
