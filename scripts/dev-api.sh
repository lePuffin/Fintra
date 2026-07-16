#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/apps/backend"
ENV_FILE="$BACKEND_DIR/.env"

if [[ -f "$ENV_FILE" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$ENV_FILE"
  set +a
  echo "Loaded environment from apps/backend/.env"
fi

cd "$BACKEND_DIR"
PYTHONPATH=src uv run python -m uvicorn fintra_backend.api.main:app --reload --host 0.0.0.0 --port 4000
