# Fintra Phase 6: Production Readiness Gap Checklists

Status: Open
Date: 2026-07-28

Purpose:

Translate specification coverage gaps into actionable implementation checklists required before enabling live trading in production.

## Specification Coverage Matrix (00-22)

Legend:

- Implemented: capability exists and is wired end-to-end
- Partial: capability exists but not complete for production
- Missing: capability not implemented

| Spec | Title | Status | What Is Missing For Production Readiness |
| --- | --- | --- | --- |
| 00 | Master Spec | Partial | Real autonomous agent behavior and runtime replacement/evolution loops |
| 01 | Database Schema v1 | Implemented | Advanced broker/accounting fields and richer operational metadata |
| 01 (V2) | Database Schema V2 Technical Design | Partial | Full schema parity for long-horizon analytics and workflow metadata |
| 02 | Service Architecture & Event Flow | Implemented | Event versioning/governance hardening and replay strategy |
| 03 | LangGraph Agent Runtime Architecture | Missing | Real LangGraph runtime, role graph orchestration, checkpointing |
| 04 | Implementation Architecture Repository Blueprint | Partial | Service decomposition boundaries and production deployment topology |
| 05 | Frontend UX Meeting Room | Implemented | Real non-demo meeting bootstrap flow from UI |
| 06 | Configuration Governance | Partial | Policy-as-config and governance override control plane |
| 07 | Agent Role Specification | Partial | KPI/reputation engine and role replacement process |
| 08 | Portfolio Risk Engine | Partial | Dynamic position sizing, risk threshold automation, multi-dimensional exposure controls |
| 09 | Temporal Workflow | Missing | Temporal workers, long-running workflows, retries/recovery, scheduled jobs |
| 10 | Tool Gateway MCP | Partial | Real MCP integrations (news, filings, valuation, browser automation) |
| 11 | Memory Knowledge System | Partial | Embeddings/vector retrieval, consolidation, contradiction handling |
| 12 | Evaluation Reputation Engine | Missing | Reputation scoring windows, minority-alpha reward, replacement triggers |
| 13 | Research Ingestion | Partial | Source dedup/versioning and confidence fusion maturity |
| 14 | Broker Execution | Partial | Real broker client integration, partial fills, slippage/settlement maturity |
| 15 | API Contract | Implemented | Production access control and contract evolution governance |
| 16 | Security & Secrets | Partial | OIDC/MFA, secrets manager, service auth, stricter prod access controls |
| 17 | Observability & Operations | Partial | Runtime dashboards/alerts wired in deployment environment and exercised |
| 18 | Testing & Simulation | Partial | Historical replay, stress/fault injection, scenario coverage |
| 19 | Deployment Infrastructure | Partial | Kubernetes/Helm or equivalent production deployment model |
| 20 | Repository Bootstrap Plan | Implemented | Production hardening of bootstrap/deployment automation |
| 21 | Execution Roadmap Epic Catalog | Partial | Operational evidence closure and sign-off gates |
| 22 | Event Catalog | Implemented | Event schema version governance and replay compatibility checks |

## Critical Go-Live Blockers (Must Close Before Live Trading)

- [ ] P6A-B01 Real agent runtime replaces deterministic stubs from runtime execution path
- [ ] P6A-B02 Temporal workflows implemented for async screening, monitoring, reporting, and maintenance jobs
- [ ] P6B-B01 Real MCP tool integrations replace deterministic adapters for production data sources
- [ ] P6C-B01 OIDC + MFA for operator actions and production control paths
- [ ] P6B-B02 Live broker client integration validated in sandbox with reconciliation and failure handling

## Strict Execution Board (Phase 6)

Board Rules:

- Every task must have: owner role, priority, dependencies, target date, and evidence link.
- A task can move to `Done` only when Acceptance Criteria and Evidence are both complete.
- Blocked tasks must include blocker reason and unblock owner.
- `LIVE_TRADING_ENABLED` must remain `false` until all P6A-P6E critical-path tasks are `Done`.

Canonical Status Codes:

- `Backlog`: not started
- `Ready`: scoped and dependency-clean
- `In Progress`: actively being implemented
- `Blocked`: waiting on dependency/decision
- `Review`: implementation complete, awaiting verification/sign-off
- `Done`: accepted with evidence captured

Priority Codes:

- `P0`: hard go-live blocker
- `P1`: required for production safety/reliability
- `P2`: important but not hard blocker

### Board Columns

| ID | Phase | Work Item | Owner Role | Priority | Status | Dependencies | Target Date | Acceptance Criteria | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

### Execution Board Rows

| ID | Phase | Work Item | Owner Role | Priority | Status | Dependencies | Target Date | Acceptance Criteria | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P6A-01 | 6A | Implement LangGraph multi-role meeting graph | Backend/AI | P0 | Backlog | None | 2026-08-08 | Real orchestrated meeting path replaces deterministic runtime in prod path | Link PR + test report |
| P6A-02 | 6A | Runtime context assembly (memory/tools/portfolio) | Backend/AI | P0 | Backlog | P6A-01 | 2026-08-12 | Agent prompts consume live context with deterministic fallback only in local/test | Integration test output |
| P6A-03 | 6A | Runtime checkpointing, timeout, cancellation | Backend/AI | P0 | Backlog | P6A-01 | 2026-08-15 | Interrupted meetings recover or terminate safely without data corruption | Failure/recovery test logs |
| P6A-04 | 6A | Temporal worker runtime integration | Platform | P0 | Backlog | None | 2026-08-19 | Temporal workers boot, register workflows, and execute jobs in staging | Worker logs + run IDs |
| P6A-05 | 6A | Screening + monitoring + reporting workflows | Platform | P0 | Backlog | P6A-04 | 2026-08-26 | Async workflows complete end-to-end with retries and idempotency | Workflow history exports |
| P6A-06 | 6A | Workflow reliability tests (retry/idempotency/recovery) | QA/Backend | P1 | Backlog | P6A-05 | 2026-08-29 | Test suite covers crash/restart and duplicate event handling | CI artifacts |
| P6B-01 | 6B | Real MCP news provider integration | Backend/Tools | P0 | Backlog | P6A-02 | 2026-09-03 | News tool returns live data with timeout and error handling | Tool trace samples |
| P6B-02 | 6B | Real filings retrieval MCP integration | Backend/Tools | P0 | Backlog | P6A-02 | 2026-09-05 | Filing retrieval works for target issuers with auditable metadata | Invocation logs |
| P6B-03 | 6B | Valuation/fundamentals MCP integration | Backend/Tools | P1 | Backlog | P6A-02 | 2026-09-09 | Valuation tool outputs non-deterministic provider-backed results | Tool verification report |
| P6B-04 | 6B | MCP reliability controls (circuit breaker/health checks) | Backend/Tools | P1 | Backlog | P6B-01, P6B-02 | 2026-09-11 | Provider failures degrade gracefully without meeting deadlock | Fault-injection evidence |
| P6B-05 | 6B | Live broker sandbox adapter + auth | Backend/Execution | P0 | Backlog | None | 2026-09-12 | Sandbox order submit/ack/fill lifecycle completes | Broker sandbox transcript |
| P6B-06 | 6B | Partial fill, slippage, reconciliation hardening | Backend/Execution | P0 | Backlog | P6B-05 | 2026-09-17 | Reconciliation detects drift and raises actionable incidents | Reconciliation test evidence |
| P6C-01 | 6C | OIDC authentication + claims mapping | Security/Backend | P0 | Review | None | 2026-09-19 | Protected endpoints require authenticated identity and mapped roles | `foundation/security.py` (TokenVerifier + SecurityContext), admin endpoints, `tests/test_security.py`; OIDC verifier swap pending real tenant |
| P6C-02 | 6C | MFA enforcement for sensitive operations | Security/Backend | P0 | Review | P6C-01 | 2026-09-23 | Live trading enable/kill-switch requires MFA challenge | `SecurityContext.require_mfa` + `mfa_required_actions`; enforced on `/admin/trading/enable` and `/admin/kill-switch/engage`; `tests/test_security.py` |
| P6C-03 | 6C | Secrets manager integration (replace local env secrets) | Security/Platform | P0 | In Progress | None | 2026-09-25 | Runtime loads secrets from vault; no production secret in repo/env files | `foundation/secrets.py` provider abstraction (env/file/chained + `secret:` refs); vault client swap pending provisioning |
| P6C-04 | 6C | Privileged action audit logging | Security/Backend | P1 | Review | P6C-01 | 2026-09-27 | Immutable actor/action audit records available for review | `foundation/audit.py` append-only `AuditLogger`; `/admin/audit` endpoint; `tests/test_security.py` |
| P6D-01 | 6D | Wire dashboard and alert seeds in deployed environment | SRE/Platform | P1 | Backlog | P6A-05, P6B-06 | 2026-10-01 | Dashboards render live telemetry; alert rules loaded | Dashboard URLs + alert config |
| P6D-02 | 6D | Metric scraping and structured log shipping validation | SRE/Platform | P1 | Backlog | P6D-01 | 2026-10-03 | Metrics and logs are queryable with retention policy active | Observability validation report |
| P6D-03 | 6D | Incident + rollback rehearsal with evidence | Ops/SRE | P1 | Backlog | P6D-02 | 2026-10-08 | Runbook and rollback drills executed with measured RTO/RPO | Drill record + sign-off |
| P6D-04 | 6D | Historical replay + fault-injection test pack | QA/Research | P1 | Backlog | P6B-04 | 2026-10-10 | Replay and chaos scenarios pass acceptance thresholds | Test report |
| P6E-01 | 6E | Production deployment topology finalization | Platform | P1 | Backlog | P6C-03 | 2026-10-11 | Approved deployment model with rollback and migration controls | Architecture decision record |
| P6E-02 | 6E | Release candidate CI evidence capture (backend/frontend) | Engineering | P1 | Backlog | P6A-06, P6D-04 | 2026-10-13 | CI green evidence attached for release commit | CI run links |
| P6E-03 | 6E | Cross-functional go-live sign-off | Engineering/Ops/Risk | P0 | Backlog | P6E-02, P6D-03 | 2026-10-15 | Engineering, Risk/Compliance, Ops approvals recorded | Signed approval document |
| P6E-04 | 6E | Live trading gate decision (`LIVE_TRADING_ENABLED`) | Engineering/Ops/Risk | P0 | Backlog | P6E-03 | 2026-10-16 | Gate remains false unless all P0 and P1 readiness criteria are done | Change ticket + runtime config evidence |

### Weekly Operating Cadence

- Monday: dependency unblock review and target-date revalidation
- Wednesday: implementation + test evidence checkpoint
- Friday: status transitions, blocker escalation, and risk log update

### Blocker Log Template

| Blocker ID | Affected Task | Blocker Description | Owner | Opened | SLA | Resolution |
| --- | --- | --- | --- | --- | --- | --- |
| BLK-001 | P6A-01 | Example placeholder | Backend/AI | YYYY-MM-DD | 3d | Pending |

## Phase 6 Step Checklist (Remaining Work)

Use this condensed checkbox list for the same execution style used by previous phase trackers.

### Step 1: Agent Runtime and Workflow Foundation

- [ ] S6-01 Complete LangGraph-based multi-role runtime in production path
- [ ] S6-02 Complete runtime context assembly and checkpoint/recovery controls
- [ ] S6-03 Complete Temporal worker setup and core async workflows
- [ ] S6-04 Complete workflow reliability tests (retry, idempotency, crash recovery)

### Step 2: Real Data Tools and Broker Execution

- [ ] S6-05 Complete real MCP integrations (news, filings, valuation)
- [ ] S6-06 Complete MCP reliability controls and tool audit enrichment
- [ ] S6-07 Complete live broker sandbox integration and auth
- [ ] S6-08 Complete partial fill/slippage/reconciliation hardening

### Step 3: Security and Governance Hardening

- [~] S6-09 OIDC authentication and role claims mapping (in-repo: bearer TokenVerifier abstraction + role mapping + config-gated auth middleware; pending: real OIDC/JWT verifier against a tenant)
- [x] S6-10 MFA enforcement for sensitive operations (step-up claim gate on live-trading enable + kill-switch engage, config-driven `mfa_required_actions`, tested)
- [~] S6-11 Secrets manager integration and rotation checks (in-repo: env/file/chained `SecretsProvider` + `secret:` reference resolution; pending: real vault client + rotation policy)
- [x] S6-12 Privileged-action audit logging and policy enforcement (append-only `AuditLogger`, audit on every privileged decision, `/admin/audit` retrieval, tested)

### Step 4: Observability, Reliability, and Simulation

- [ ] S6-13 Complete dashboard/alert wiring in deployment environment
- [ ] S6-14 Complete metric scraping and structured log shipping validation
- [ ] S6-15 Complete incident + rollback rehearsal with recorded evidence
- [ ] S6-16 Complete historical replay and fault-injection test pack

### Step 5: Production Gate and Sign-Off

- [ ] S6-17 Complete production deployment topology and migration/rollback controls
- [ ] S6-18 Complete backend/frontend release-candidate CI evidence capture
- [ ] S6-19 Complete Engineering, Risk/Compliance, and Operations sign-off
- [ ] S6-20 Keep LIVE_TRADING_ENABLED=false until all P0/P1 board items are Done
