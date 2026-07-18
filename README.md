# Fintra

Fintra is an AI-assisted investment meeting and execution platform. The project currently has a working backend vertical slice and early Phase 2 backend expansion completed.

## Current Scope

- Core specification set is defined under [doc/specifications](doc/specifications)
- Backend service is implemented in [apps/backend](apps/backend)
- Canonical contracts (enums, DTOs, events), governance rules, event publishing, and API/websocket slice are in place
- Database schema, repositories, domain services, and deterministic runtime path are implemented and tested
- Phase 2 Milestone 1 backend expansion is complete:
 	- persisted meeting participants
 	- persisted meeting messages
 	- persisted thesis versions

## Implementation Status

- Phase 1: Completed
- Phase 2: In progress (Milestone 1 done; reporting, observability persistence, and API completion pending)
- Phase 3 to Phase 5: Planned and blocked on Phase 2 exit criteria

Trackers:

- [doc/implementation_task_tracker.md](doc/implementation_task_tracker.md)
- [doc/implementation_phase_trackers.md](doc/implementation_phase_trackers.md)
- [doc/implementation_phase_2_backend_expansion_tracker.md](doc/implementation_phase_2_backend_expansion_tracker.md)
- [doc/implementation_phase_3_frontend_tracker.md](doc/implementation_phase_3_frontend_tracker.md)
- [doc/implementation_phase_4_intelligence_data_tracker.md](doc/implementation_phase_4_intelligence_data_tracker.md)
- [doc/implementation_phase_5_production_tracker.md](doc/implementation_phase_5_production_tracker.md)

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

## Repository Layout

- [apps/backend](apps/backend): FastAPI backend, contracts, domain services, persistence, migrations, tests
- [doc/specifications](doc/specifications): master and subsystem specifications
- [doc](doc): implementation trackers and delivery planning

## Near-Term Next Scope

- Add report and report-version persistence
- Add report generation and retrieval endpoints
- Add tool trace and cost persistence
- Expand meeting history and portfolio read APIs
- Complete Phase 2 integration quality gates
