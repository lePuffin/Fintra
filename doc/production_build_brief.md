# Fintra Production Build Brief

Status: Implementation Control Document
Date: 2026-07-30

## Purpose

This document defines the intended production build target for Fintra.

It is the final control brief for Codex implementation work. The specification set describes the system in detail; this brief resolves build posture, production boundaries, non-negotiable safety gates, and acceptance criteria.

The implementation objective is to build the complete private Fintra application as one integrated product. Historical phases and phase trackers remain useful context, but they do not constrain implementation order. Work may be sequenced by dependency and risk, but the target is the complete production-ready system described here.

---

# 1. Product Target

Build Fintra as a private AI-assisted investment meeting, portfolio, reporting, monitoring, and execution platform.

The production application must include:

- Command Center
- Meeting Room
- Portfolio and thesis views
- Reports
- Monitoring and alerts
- Admin, governance, and safety controls
- API gateway
- Backend services
- Real AI runtime path
- Real data-tool integration path
- Broker sandbox execution path
- Production deployment package

The first production target is not a public marketing website.

Fintra is an authenticated private operator application.

---

# 2. Trading Scope

The production build must support:

- Paper trading
- Broker sandbox trading
- Live-trading control gates

Live trading must remain disabled by default.

`LIVE_TRADING_ENABLED` must remain `false` unless every production safety gate in this document is satisfied and an explicit operator/governance action enables it.

The first production-ready build must prove the complete broker sandbox lifecycle before live trading can be considered:

- Authentication to broker sandbox
- Order submission
- Order acknowledgement
- Fill or rejection handling
- Partial fill handling
- Slippage recording
- Cash and position reconciliation
- Incident generation on drift
- Audit trail for every execution action

Live trading implementation may exist behind gates, but live order execution must not be enabled by default.

---

# 3. Deployment Target

Primary deployment target:

Docker Compose production candidate.

The production deployment package must include:

- Backend service
- Frontend service
- PostgreSQL
- KeyDB or equivalent event/cache service
- Temporal worker/runtime service when workflows are enabled
- Migration execution path
- Health and readiness checks
- Metrics endpoint
- Structured logs
- Configurable host ports
- Environment-file based local/staging configuration

Kubernetes, Helm, or cloud-provider-specific deployment may be added later, but the first complete build must be operable through Docker Compose.

---

# 4. Authentication and Authorization

The production architecture must be OIDC-ready.

Required posture:

- OIDC/JWT verifier abstraction in backend
- Role and claims mapping
- MFA/step-up claim support for sensitive actions
- Admin-token or local-dev fallback allowed only outside production
- Role-based authorization for protected endpoints
- Privileged action audit logging

Sensitive operations requiring MFA or equivalent step-up proof:

- Enable live trading
- Disable kill switch
- Modify governance limits
- Modify broker credentials or trading permissions
- Execute emergency liquidation or forced close actions
- Rotate production secrets

Production deployments must not rely on unauthenticated operator paths.

---

# 5. External Providers

The implementation must use provider abstractions and capability routing.

Provider choices may remain configurable, but the system must expose concrete integration slots for:

- News and market events
- SEC or regulatory filings
- Fundamentals and valuation data
- Market prices
- Broker sandbox execution
- Optional browser or MCP-assisted research tools

If final provider accounts are not available during implementation, adapters must support:

- Deterministic local/test mode
- Mock provider mode
- Real provider mode
- Timeout handling
- Circuit breaker behavior
- Provider health tracking
- Tool trace and cost recording

Production go-live requires real provider credentials and verification evidence.

---

# 6. AI Runtime

The production path must use real LangGraph-based orchestration.

Required runtime posture:

- Multi-role meeting graph
- Chairman/process-control behavior
- Research Lead, Evaluation Lead, Risk Officer, and Portfolio Manager roles
- Runtime context assembly from memory, tools, portfolio state, thesis state, and recent events
- Checkpointing
- Timeout handling
- Cancellation handling
- Deterministic fallback for tests and local development only
- Clear feature flag or configuration boundary between deterministic and production runtime paths

The production runtime must not depend on deterministic role stubs for real meeting execution.

---

# 7. Workflow Runtime

Temporal or an equivalent durable workflow runtime must be implemented for long-running and scheduled operations.

Required workflows:

- Research screening
- Portfolio monitoring
- Report generation
- Reconciliation
- Alert follow-up
- Maintenance jobs

Workflow requirements:

- Idempotency
- Retry policies
- Timeout policies
- Recovery after worker restart
- Correlation with event store and audit records
- Operator-visible status

---

# 8. Frontend Scope

The frontend must be the actual private application, not a landing page.

Required views:

- Command Center
- Meeting Room
- Thesis detail
- Portfolio overview
- Position detail
- Reports list and report detail
- Monitoring and alerts
- Notifications center
- Admin and governance controls
- Broker/trading readiness status
- Runtime/provider health status

Required UX behavior:

- Live updates through WebSocket channels
- Clear loading, empty, error, degraded, and recovery states
- Operator-safe controls for high-risk actions
- Confirmation and MFA/step-up flows for sensitive actions
- Responsive desktop and mobile layout
- Accessible form controls and navigable state
- No hidden reliance on demo-only data in production mode

Frontend terminology must follow the canonical contracts:

- Domain event names remain lowercase catalog names such as `meeting.started`
- API DTO event names remain typed names such as `MeetingStarted`
- WebSocket routing topics use `ws.*`
- Decisions use `DecisionType`
- Executions use `TradeAction`
- Thesis changes use `ThesisStatus`

---

# 9. Backend Scope

The backend must expose a production-ready API gateway and service layer.

Required backend capabilities:

- Stable REST APIs
- WebSocket gateway
- Contract-versioned DTOs
- PostgreSQL persistence
- Alembic migrations
- Event store
- Domain services
- Runtime orchestration
- Research ingestion
- Memory and knowledge graph services
- Tool gateway
- Portfolio and risk services
- Broker execution services
- Reports
- Observability
- Admin/security endpoints

PostgreSQL is the authoritative platform state store.

Events describe state changes and drive integration, observability, replay, and auditability. Events do not replace database truth.

---

# 10. Data and Schema Scope

Database implementation must align with Database Schema V2.

Required data coverage:

- Users and roles
- Agents and agent reviews
- Securities and watchlists
- Sources, documents, facts, and knowledge entries
- Ideas, theses, and thesis versions
- Meetings, participants, messages, votes, and decisions
- Portfolios, positions, lots, snapshots, and performance metrics
- Broker accounts, orders, executions, cash transactions, and FX conversions
- Reports and report versions
- Tool traces
- Agent and meeting costs
- LangGraph checkpoints
- Schedules
- Risk rules
- Model and prompt configuration
- Event store
- Audit records

Data retention must be externally configurable.

---

# 11. Governance and Safety

Governance must be enforced as runtime policy, not only documentation.

Required controls:

- Kill switch
- Live-trading enablement gate
- Risk limits
- Portfolio permissions
- Broker permissions
- Tool permissions
- Role-based authorization
- MFA/step-up enforcement for sensitive actions
- Privileged action audit log
- Policy-as-config path
- Safe defaults for local, staging, and production

Default posture:

- Paper trading enabled
- Broker sandbox can be enabled after configuration
- Live trading disabled
- High-risk actions require explicit operator approval

---

# 12. Observability and Operations

The production build must include operational visibility from the start.

Required observability:

- `/health`
- `/ready`
- `/version`
- `/services`
- `/metrics`
- Structured JSON logs
- Request ID and trace ID propagation
- Runtime event logging
- Tool trace logging
- Cost tracking
- Alert rule seed
- Dashboard seed
- Incident records
- Reconciliation drift alerts

Langfuse integration remains optional but supported through configuration.

Production acceptance requires evidence that dashboards, metrics, logs, and alerts work in the deployed environment.

---

# 13. Reports

Reports are first-class product artifacts.

Required report behavior:

- Markdown output
- Structured JSON output
- Version history
- Meeting linkage
- Thesis linkage
- Decision summary
- Vote summary
- Evidence summary
- Tool and source references
- Cost summary
- Execution outcome when applicable
- Explainability section

Reports must be retrievable through API and visible in the frontend.

---

# 14. Testing and Simulation

Testing must prove production behavior, not only unit correctness.

Required test layers:

- Backend unit tests
- Backend integration tests
- Frontend component tests
- Frontend integration tests
- Contract tests
- Database migration tests
- Event contract tests
- WebSocket rendering tests
- Runtime orchestration tests
- Workflow retry/idempotency tests
- Broker sandbox tests
- Reconciliation tests
- Security and authorization tests
- Fault-injection tests
- Historical replay or scenario simulation tests

Deterministic runtime paths are allowed for tests, but production-path tests must exercise real orchestration boundaries.

---

# 15. Implementation Rules for Codex

Codex must treat this as one complete implementation target.

Historical phase documents are reference material only.

Implementation order should be chosen by dependency and risk:

1. Stabilize contracts, schema, and settings.
2. Build missing backend production capabilities.
3. Build real runtime and workflow paths.
4. Integrate provider, tool, and broker sandbox adapters.
5. Complete frontend workflows against real APIs.
6. Wire observability, safety, and deployment evidence.
7. Run full verification.

This is sequencing, not phased scope reduction.

Codex must not stop after a thin slice if the request is to build the production application.

When provider credentials or external services are unavailable, Codex must:

- Implement the real integration boundary.
- Provide deterministic and mock modes.
- Document the missing credential or external dependency.
- Keep production gates closed.

---

# 16. Acceptance Criteria

The build is production-ready for paper and broker sandbox operation when:

- Frontend and backend run through Docker Compose.
- All migrations apply cleanly.
- Backend health/readiness/version/services/metrics endpoints work.
- Auth protects production endpoints.
- MFA/step-up is enforced for sensitive actions.
- Command Center displays real backend state.
- Meeting Room runs through real LangGraph production path.
- WebSocket events render correctly.
- Research, memory, tool, and portfolio context affect runtime decisions.
- Reports are generated, versioned, and visible.
- Event store uses canonical event names.
- Broker sandbox order lifecycle works end to end.
- Reconciliation detects and reports drift.
- Kill switch blocks trading.
- Live trading remains disabled by default.
- Metrics, logs, alerts, and dashboards are wired and verified.
- Backend tests pass.
- Frontend tests pass.
- Build artifacts succeed.
- Deployment runbook and rollback plan are executable.

The build is not live-trading-ready until:

- Real broker production credentials are configured.
- Real provider credentials are configured.
- Production OIDC/MFA tenant is configured.
- Secrets manager or approved production secret backend is configured.
- Broker sandbox evidence is accepted.
- Fault-injection and reconciliation evidence is accepted.
- Operations, engineering, and risk/compliance sign-off are recorded.
- `LIVE_TRADING_ENABLED` is explicitly enabled through audited governance action.

---

# 17. Explicit Non-Goals

The first production build does not require:

- Public marketing website
- Public user registration
- Multi-tenant SaaS billing
- Kubernetes deployment
- Mobile native app
- Fully autonomous live trading without operator gates
- Live trading enabled by default

---

# 18. Source Documents

This brief is governed by:

- `doc/specifications/00_Master_Spec_v0.1.md`
- `doc/specifications/01_Database_Schema_V2_Technical_Design.md`
- `doc/specifications/02_Service_Architecture_Event_Flow_v1.md`
- `doc/specifications/03_LangGraph_Agent_Runtime_Architecture_v1.md`
- `doc/specifications/04_Implementation_Architecture_Repository_Blueprint_v1.md`
- `doc/specifications/05_Frontend_UX_Meeting_Room_Specification_v1.md`
- `doc/specifications/06_Configuration_Governance_Specification_v1.md`
- `doc/specifications/07_Agent_Role_Specification_v1.md`
- `doc/specifications/08_Portfolio_Risk_Engine_Specification_v1.md`
- `doc/specifications/09_Temporal_Workflow_Specification_v1.md`
- `doc/specifications/10_Tool_Gateway_MCP_Specification_v1.md`
- `doc/specifications/11_Memory_Knowledge_System_Specification_v1.md`
- `doc/specifications/12_Evaluation_Reputation_Engine_Specification_v1.md`
- `doc/specifications/13_Research_Ingestion_Specification_v1.md`
- `doc/specifications/14_Broker_Execution_Specification_v1.md`
- `doc/specifications/15_API_Contract_Specification_v1.md`
- `doc/specifications/16_Security_Secrets_Specification_v1.md`
- `doc/specifications/17_Observability_Operations_Specification_v1.md`
- `doc/specifications/18_Testing_Simulation_Specification_v1.md`
- `doc/specifications/19_Deployment_Infrastructure_Specification_v1.md`
- `doc/specifications/20_Repository_Bootstrap_Plan_v1.md`
- `doc/specifications/21_Execution_Roadmap_Epic_Catalog_v1.md`
- `doc/specifications/22_Event_Catalog_Specification_v1.md`
- `doc/specifications/23_Benchmark_Evaluation_Framework.md`
- `doc/specifications/24_Capability_Provider_Framework.md`
- `doc/specifications/25_Evidence_Knowledge_Graph.md`
- `doc/specifications/26_Organizational_Evolution_Self_Optimization.md`

End of Document
