# Fintra Phase 6 Tracker: Go-Live Operations and Production Validation

Status: In Progress

Evidence snapshot (2026-07-27):

- Docker daemon connectivity verified (`docker version` client+server).
- Composed stack started successfully with a host-port override for KeyDB (`KEYDB_HOST_PORT=6380`) to avoid local `6379` collision.
- `docker compose ps` confirmed healthy `postgres`, `keydb`, and `backend` containers.
- Backend logs confirmed migration execution through `20240720_0003` and successful Uvicorn startup.
- Composed runtime endpoints validated: `/health`, `/ready`, `/version`, `/services`, `/metrics`.
- A Postgres runtime defect (`varchar = uuid` in research ingestion) was discovered and fixed by aligning ORM UUID annotation mapping to `String(36)`.
- Explicit paper-trading + reconciliation smoke executed inside composed backend runtime (`fill_state=filled`, `recon_clean=True`, `matched=1`).

Purpose:

Close remaining operational/documentation gaps required for a controlled production go-live after Phase 5 implementation.

Primary goal:

Validate deployed behavior in a real Docker/PostgreSQL/KeyDB environment, complete observability operating artifacts, and secure formal sign-off.

Companion checklist:

- `implementation_phase_6_production_readiness_gap_checklists.md`

## Exit Criteria

- composed runtime is executed and validated against real Docker services
- release commit evidence is captured for backend/frontend CI and image build
- observability dashboards and alerts are available and reviewed
- operations runbook and rollback plan are rehearsed
- engineering, risk/compliance, and operations sign-off are recorded

## Milestone 1: Runtime Validation in Docker

- [x] `P6-T01` Run `docker compose up` with PostgreSQL, KeyDB, backend and capture healthy state evidence
- [x] `P6-T02` Execute migration and readiness validation against composed runtime
- [x] `P6-T03` Execute paper-trading and reconciliation smoke flow in composed runtime

## Milestone 2: Observability Operations

- [x] `P6-T04` Provide dashboard seed definitions/documentation for exposed metrics
- [x] `P6-T05` Provide alerting rule seeds for backend health and broker-disruption patterns
- [ ] `P6-T06` Wire metric scraping and log shipping in deployment environment and validate data flow

## Milestone 3: Operational Readiness

- [x] `P6-T07` Document kill-switch and incident escalation runbook
- [x] `P6-T08` Document rollback procedure and acceptance criteria
- [ ] `P6-T09` Rehearse runbook/rollback in staging and capture evidence

## Milestone 4: Final Go-Live Gate

- [ ] `P6-T10` Capture backend CI green evidence on release commit
- [ ] `P6-T11` Capture frontend CI green evidence on release commit
- [ ] `P6-T12` Record Engineering, Risk/Compliance, and Operations sign-off

## Milestone 5: Critical Missing Capability Closure

- [ ] `P6-T13` Replace deterministic/demo runtime paths with real agent orchestration for production meeting execution
- [ ] `P6-T14` Implement Temporal-based async workflows for screening/monitoring/reporting operations
- [ ] `P6-T15` Integrate real MCP data/tool providers and validate tool reliability controls
- [ ] `P6-T16` Implement production auth/security baseline (OIDC, MFA, secrets manager)
- [ ] `P6-T17` Validate live broker sandbox integration and reconciliation controls

## Suggested Execution Order

1. `P6-T01` to `P6-T03`
2. `P6-T04` to `P6-T06`
3. `P6-T07` to `P6-T09`
4. `P6-T10` to `P6-T12`
5. `P6-T13` to `P6-T17`
