# Fintra

Fintra is an AI-assisted investment meeting and execution platform. The project currently has a working backend vertical slice and early Phase 2 backend expansion completed.

## Current Scope

- Core specification set is defined under [doc/specifications](doc/specifications)
- Backend service is implemented in [apps/backend](apps/backend)
- Canonical contracts (enums, DTOs, events), governance rules, event publishing, and API/websocket slice are in place
- Database schema, repositories, domain services, and deterministic runtime path are implemented and tested
- Phase 2 backend expansion is complete:
  - persisted meeting participants, messages, and thesis versions
  - report generation with versioned markdown and JSON output
  - tool trace and agent/meeting cost persistence with aggregation
  - report, portfolio read, and richer meeting history endpoints
  - application orchestration layer separated from transport code
- Phase 4 intelligence and data platform is complete:
  - research ingestion with source/document/fact persistence, trust scoring, and discovery lead screening into theses
  - memory layers (working, agent, firm) with thesis memory, a fact graph, and hybrid retrieval
  - a tool gateway with role-based permissions, audit trail, tool events, and deterministic adapters
  - runtime that consumes retrieved memory and tool findings and persists decision artifacts
  - REST endpoints and DTOs for research, memory, and tool operations
- Phase 5 production readiness and live-trading readiness is complete:
  - a `foundation` layer (env-layered settings, service registry, telemetry) and an app factory with `/health`, `/ready`, `/version`, `/services`, and `/metrics`
  - Docker Compose stack (PostgreSQL + KeyDB + backend), backend Dockerfile, and PostgreSQL-ready runtime via `DATABASE_URL`
  - Compose host ports are configurable via `POSTGRES_HOST_PORT`, `KEYDB_HOST_PORT`, and `BACKEND_HOST_PORT` to avoid local port collisions
  - structured JSON logging with request-ID propagation, Prometheus metrics, and observability middleware
  - GitHub Actions CI for backend and frontend, including a PostgreSQL integration job and image build
  - paper-broker adapter, reconciliation, kill-switch and trading-enablement gate (live disabled by default), and a frozen contract surface

## Implementation Status

- Phase 1: Completed
- Phase 2: Completed
- Phase 3: Completed (frontend integration)
- Phase 4: Completed (backend intelligence and data platform)
- Phase 5: Completed (production readiness and live-trading readiness)
- Phase 6: In Progress (go-live operations and production validation)

Trackers:

- [doc/implementation_task_tracker.md](doc/implementation_task_tracker.md)
- [doc/implementation_phase_trackers.md](doc/implementation_phase_trackers.md)
- [doc/implementation_phase_2_backend_expansion_tracker.md](doc/implementation_phase_2_backend_expansion_tracker.md)
- [doc/implementation_phase_3_frontend_tracker.md](doc/implementation_phase_3_frontend_tracker.md)
- [doc/implementation_phase_4_intelligence_data_tracker.md](doc/implementation_phase_4_intelligence_data_tracker.md)
- [doc/implementation_phase_5_production_tracker.md](doc/implementation_phase_5_production_tracker.md)
- [doc/implementation_phase_6_go_live_operations_tracker.md](doc/implementation_phase_6_go_live_operations_tracker.md)
- [doc/observability_dashboard_seed.md](doc/observability_dashboard_seed.md)
- [doc/alerting_rules_seed.yml](doc/alerting_rules_seed.yml)
- [doc/live_trading_operations_runbook.md](doc/live_trading_operations_runbook.md)
- [doc/live_trading_rollback_plan.md](doc/live_trading_rollback_plan.md)

## Backend Quick Start

Requirements:

- Python 3.12+
- uv

From [apps/backend](apps/backend):

1. Install dependencies with uv sync
2. Run migrations with make migrate
3. Start API server with make run

Useful commands:

- make test
- make lint
- make typecheck

## Full Setup (Do It Yourself)

This section gives a reproducible setup path for local development and Docker runtime.

Requirements:

- Git
- Python 3.12+
- Node.js 22+
- npm 10+
- uv
- Docker Engine + Docker Compose plugin

1. Clone and open the repository

```bash
git clone <your-repo-url>
cd Fintra
```

1. Backend setup (local)

```bash
cd apps/backend
uv sync
cp .env.example .env
make migrate
make test
make lint
make typecheck
```

1. Frontend setup (local)

```bash
cd ../frontend
npm ci
npm run test
npm run lint
npm run build
```

1. Run backend locally

```bash
cd ../backend
make run
```

1. Run frontend locally

```bash
cd ../frontend
npm run dev
```

1. Run composed stack with Docker

```bash
cd /path/to/Fintra
docker compose up -d --build
```

If port 6379 is already in use locally, override KeyDB host port:

```bash
KEYDB_HOST_PORT=6380 docker compose up -d --build
```

1. One-command start and stop (backend + frontend)

```bash
./scripts/start_all.sh
./scripts/stop_all.sh
```

Optional overrides:

```bash
KEYDB_HOST_PORT=6380 BACKEND_HOST_PORT=8000 FRONTEND_PORT=5173 ./scripts/start_all.sh
```

Useful compose checks:

```bash
docker compose ps
curl http://localhost:8000/health
curl http://localhost:8000/ready
curl http://localhost:8000/metrics
docker compose logs backend --tail=120
```

1. Optional Langfuse-style runtime event export

Set in `apps/backend/.env` (or compose env):

```bash
LANGFUSE_ENABLED=true
LANGFUSE_HOST=https://cloud.langfuse.com
LANGFUSE_PUBLIC_KEY=<public-key>
LANGFUSE_SECRET_KEY=<secret-key>
```

The backend emits structured runtime events through logger `fintra.langfuse`.

1. Shutdown

```bash
docker compose down
```

Troubleshooting:

- Docker permission denied on `/var/run/docker.sock`:
  add your user to `docker` group and start a new shell.
- Compose port conflict (for example 6379):
  use `KEYDB_HOST_PORT=6380` (or another free port).
- Browser shows `Unable to reach backend ... (Failed to fetch)`:
  ensure backend is running and CORS allows your frontend origin via `CORS_ALLOW_ORIGINS`.
- Frontend Vitest worker timeout:
  this repo uses a stable single-worker vm-fork test pool in `apps/frontend/vite.config.ts`.

## Repository Layout

- [apps/backend](apps/backend): FastAPI backend, contracts, domain services, persistence, migrations, tests
- [doc/specifications](doc/specifications): master and subsystem specifications
- [doc](doc): implementation trackers and delivery planning

## Near-Term Next Scope

- Execute the Docker Compose stack and CI workflows with production-like evidence capture
- Wire metrics scraping/log shipping and verify alert delivery in deployment environment
- Rehearse runbook and rollback procedures and capture sign-offs
