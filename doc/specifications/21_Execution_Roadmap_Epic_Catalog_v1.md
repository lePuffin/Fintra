
# Digital Investment Firm
# Execution Roadmap & Epic Catalog v1.0

Status: Approved

## Purpose

Convert the complete specification set into an executable implementation roadmap.

This document becomes the master backlog for human developers and coding agents.

---

# Planning Strategy

Roadmap organization:

- Capability-driven
- Business-value driven
- Dependency aware

Capabilities take precedence over technical layers.

---

# Development Phases

Phase 1
- Meeting Room MVP

Phase 2
- Research Ingestion

Phase 3
- Memory & Knowledge

Phase 4
- Thesis Lifecycle

Phase 5
- Portfolio Simulation

Phase 6
- Paper Trading

Phase 7
- Live Trading

Phase 8
- Autonomous Fund

---

# Definition of Done

Every story requires:

- Working implementation
- Tests
- Documentation
- Metrics
- Observability
- Acceptance criteria satisfied

---

# Technical Debt

Technical debt is maintained as a dedicated backlog.

Technical debt is never hidden inside feature work.

---

# Architecture Compliance

Every Epic references:

- Specifications
- Database entities
- APIs
- Contracts
- Acceptance criteria

---

# Epic 001 — Repository Bootstrap

Size: M

Goal:

Create the monorepo foundation.

Features:

- UV Workspace
- NPM Workspace
- Docker Compose
- FastAPI skeletons
- React skeleton
- PostgreSQL
- KeyDB
- Temporal
- Langfuse

Success Criteria:

- Repository builds successfully
- Services start successfully
- CI pipeline operational

---

# Epic 002 — Meeting Room Foundation

Size: L

Goal:

Create the first visible product.

Features:

- Meeting entity
- WebSocket streaming
- Agent messages
- Meeting state
- Meeting UI shell

Success Criteria:

- User sees live meeting activity
- Messages stream in real time

---

# Epic 003 — Agent Runtime Foundation

Size: L

Goal:

Enable autonomous discussions.

Features:

- LangGraph integration
- Chairman agent
- Voting
- Governance enforcement
- Budget enforcement

Success Criteria:

- Agents discuss a topic
- Chairman controls flow
- Meeting terminates correctly

---

# Epic 004 — Cost Tracking

Size: M

Goal:

Track AI spending from day one.

Features:

- Agent costs
- Meeting costs
- Model costs
- Tool costs

Success Criteria:

- Every message has attributable cost

---

# Epic 005 — Observability Foundation

Size: M

Goal:

Observe system behavior.

Features:

- Langfuse
- Tracing
- Metrics
- Logging

Success Criteria:

- Complete trace for every meeting

---

# Epic 006 — Live Research Ingestion

Size: XL

Goal:

Continuously discover opportunities.

Features:

- News ingestion
- Fact extraction
- Lead generation
- Discovery workflows

Success Criteria:

- Live news produces actionable leads

---

# Epic 007 — Memory Foundation

Size: L

Goal:

Persistent organizational knowledge.

Features:

- Shared memory
- Personal memory
- Retrieval
- Consolidation

Success Criteria:

- Agents recall historical context

---

# Epic 008 — Thesis Lifecycle

Size: XL

Goal:

Formal investment thesis management.

Features:

- Thesis creation
- Thesis versioning
- Thesis status transitions
- Evidence tracking

Success Criteria:

- Complete thesis lifecycle supported

---

# Epic 009 — Portfolio Simulation

Size: XL

Goal:

Simulate investment decisions.

Features:

- Positions
- Cash
- PnL
- Risk metrics

Success Criteria:

- Portfolio evolves from agent decisions

---

# Epic 010 — Reputation System

Size: L

Goal:

Measure agent performance.

Features:

- Reputation
- Influence
- Historical evaluation
- Accountability

Success Criteria:

- Agent decisions impact reputation

---

# Epic 011 — Paper Trading

Size: XL

Goal:

Validate execution safely.

Features:

- Broker adapter
- Order lifecycle
- Paper execution
- Reconciliation

Success Criteria:

- End-to-end paper trading operational

---

# Epic 012 — Risk Engine

Size: XL

Goal:

Protect capital.

Features:

- Position sizing
- Exposure limits
- Risk limits
- Emergency controls

Success Criteria:

- Trades blocked when violating policy

---

# Epic 013 — Live Trading

Size: XL

Goal:

Deploy real capital.

Features:

- Live broker execution
- Governance approval
- Certification validation

Success Criteria:

- Real orders can be executed safely

---

# Epic 014 — Autonomous Position Management

Size: XL

Goal:

Manage positions continuously.

Features:

- Monitoring
- Re-evaluation
- Exit decisions
- Emergency liquidation

Success Criteria:

- Positions managed without user intervention

---

# Epic 015 — Command Center

Size: L

Goal:

Provide operational visibility.

Features:

- Executive dashboard
- Agent dashboard
- Portfolio dashboard
- Operations dashboard

Success Criteria:

- Entire firm visible from one interface

---

# GitHub Projects

GitHub Projects is the implementation source of truth.

Documents define intent.

GitHub Projects defines execution.

---

# Story Structure

Epic
→ Feature
→ Story
→ Task

Tasks may be generated automatically by implementation agents.

---

# Effort Estimation

Allowed sizes:

- XS
- S
- M
- L
- XL

Avoid hour-based estimates.

---

# Dependency Management

Every Epic identifies:

- Blocking dependencies
- Upstream dependencies
- Downstream consumers

---

# Initial MVP Scope

The first user-visible milestone:

- Four agents
- Real-time discussion
- Voting
- Cost tracking
- Final recommendation

Research source:

- Live news from day one

Excluded:

- Trading
- Portfolio execution
- Live capital

---

# Initial Agent Roles

- Chairman
- Research Analyst
- Risk Analyst
- Portfolio Manager

---

# Success Criteria for MVP

User can:

- Create a meeting
- Watch agents discuss
- Observe votes
- See costs
- Receive final recommendation

---

# Guiding Principle

The first thing the user should experience is:

"Four agents discussing an investment opportunity in real time."

Everything else builds on top of that foundation.

End of Document
