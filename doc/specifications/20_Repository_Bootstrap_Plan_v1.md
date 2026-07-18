
# Digital Investment Firm

# Repository Bootstrap Plan v1.0

Status: Approved

## Objective

Transform the platform specifications into an implementation-ready monorepo.

Primary goal:

Get a working Meeting Room with visible multi-agent discussions as early as possible.

---

# Technology Stack

## Frontend

- React
- Vite
- TypeScript
- Zustand
- shadcn/ui
- Recharts
- TradingView widgets

## Backend

- Python
- FastAPI
- UV
- Pydantic v2
- SQLAlchemy 2.0

## Agent Runtime

- LangGraph
- Custom Governance Runtime

## Database

- PostgreSQL
- Alembic

## Cache & Event Bus

- KeyDB
- Redis-compatible API
- Pub/Sub

## Workflow Engine

- Temporal

## Observability

- Langfuse
- Prometheus

---

# Repository Structure

/
├── apps/
├── packages/
├── reports/
├── docker/
├── scripts/
├── docs/
└── .github/

---

# Applications

/apps

frontend/
api-gateway/
meeting-service/
research-ingestion-service/
portfolio-service/
execution-service/
tool-gateway/
memory-service/

Each application is independently deployable.

---

# Shared Packages

/packages

domain/
contracts/
database/
observability/
governance/
testing/
configuration/
event-bus/
agent-runtime/
workflow-runtime/

---

# Frontend

Responsibilities:

- Command Center
- Meeting Room
- Portfolio Views
- Reports
- Thesis Workspace
- Operations Dashboards

Communication:

REST + WebSocket through API Gateway.

---

# API Gateway

Responsibilities:

- Authentication
- Authorization
- Request Routing
- WebSocket Routing
- Rate Limiting
- Request Tracing

Single platform entry point.

---

# Meeting Service

Responsibilities:

- Meeting lifecycle
- Meeting state
- Voting
- Chairman interaction
- Meeting events

---

# Agent Runtime

Responsibilities:

- Agent execution
- Agent orchestration
- Interruptions
- Governance enforcement
- Tool access control

Implemented using:

LangGraph + Custom Runtime

---

# Research Ingestion Service

Responsibilities:

- Article ingestion
- Fact extraction
- Discovery
- Lead generation
- Event creation

---

# Portfolio Service

Responsibilities:

- Portfolio state
- Exposure
- PnL
- Risk metrics
- Position tracking

---

# Execution Service

Responsibilities:

- Order creation
- Broker communication
- Reconciliation
- Execution auditing

---

# Tool Gateway

Responsibilities:

- MCP integration
- Tool execution
- Tool validation
- Tool auditing

MCP-first architecture.

---

# Memory Service

Responsibilities:

- Shared memory
- Personal memory
- Embeddings
- Retrieval

---

# Database Package

/packages/database

Contains:

- SQLAlchemy models
- Alembic migrations
- Repositories
- Database utilities

Single source of database ownership.

---

# Contracts Package

/packages/contracts

Contains:

- DTOs
- Event schemas
- Shared contracts

Used by frontend and backend.

---

# Configuration Package

/packages/configuration

Responsibilities:

- OKF loading
- Validation
- Environment overrides
- Configuration inheritance

Services never read OKF files directly.

---

# Event Bus Package

/packages/event-bus

Defines:

- EventBus interface
- KeyDB implementation

Future support:

- NATS
- Kafka

---

# Observability Package

/packages/observability

Contains:

- Langfuse integration
- Tracing
- Metrics
- Logging

Shared across services.

---

# Workflow Package

/packages/workflow-runtime

Contains:

- Temporal workflows
- Temporal activities
- Workflow helpers

---

# Testing Package

/packages/testing

Contains:

- Simulations
- Historical replays
- Benchmarking
- Certification tools

---

# Reports Directory

/reports

Stores:

- Markdown reports
- Generated exports
- Certification reports
- Portfolio reports

Metadata remains in PostgreSQL.

---

# Local Development

Supports:

- Native execution
- Docker Compose

Both are first-class.

---

# Docker Strategy

Shared base images.

Per-service Dockerfiles.

Benefits:

- Faster builds
- Consistent runtime

---

# Local Models

Supported:

- Not part of the current approved provider baseline

Provider abstraction remains available for future extensions.

---

# Service Communication

Commands:

REST

Events:

Event Bus

Realtime:

WebSocket

---

# Startup Validation

Services validate:

- Database
- KeyDB
- Temporal
- Configuration

Fail fast.

---

# Initial MVP Scope

Goal:

Observe agents discussing investments.

MVP Services:

frontend
api-gateway
meeting-service
agent-runtime

Everything else may be mocked.

---

# MVP Capabilities

Support:

- Multiple agents
- Streaming messages
- Chairman moderation
- Voting
- Cost tracking

No trading required initially.

---

# Phase 1

Meeting Room MVP

Deliver:

- Agent discussion
- Streaming UI
- Voting
- Cost tracking

---

# Phase 2

Research Ingestion

Deliver:

- News ingestion
- Fact extraction
- Lead generation

---

# Phase 3

Memory System

Deliver:

- Shared memory
- Personal memory
- Retrieval

---

# Phase 4

Portfolio Simulation

Deliver:

- Positions
- PnL
- Thesis tracking

---

# Phase 5

Paper Trading

Deliver:

- Broker integration
- Paper execution
- Monitoring

---

# Phase 6

Live Trading

Deliver:

- Governance approval
- Certification pipeline
- Live broker execution

---

# Development Principles

1. PostgreSQL is the source of truth.
2. API Gateway is the only entry point.
3. Events are first-class.
4. MCP-first tool architecture.
5. LangGraph provides orchestration.
6. Governance controls agents.
7. Capital protection overrides convenience.
8. Build visibility before automation.

End of Document
