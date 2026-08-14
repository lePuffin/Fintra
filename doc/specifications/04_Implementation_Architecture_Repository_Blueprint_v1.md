
# Digital Investment Firm

# Implementation Architecture & Repository Blueprint v1.0

Status: Approved

## Key Decisions

- Monorepo
- Backend modular monolith
- Agent runtime as dedicated service
- Research ingestion as dedicated service
- Memory service as dedicated service
- Temporal for orchestration
- KeyDB (Redis API) as event backbone
- REST + WebSocket
- Workspace packages (Python/uv)
- Workspace apps (React/npm)
- Hot-reload configuration
- Local workstation deployment target

## Repository Layout

digital-investment-firm/

apps/
├── web/
└── admin/

backend/
└── packages/
    ├── api/
    ├── meeting_service/
    ├── agent_runtime/
    ├── memory_service/
    ├── research_ingestion/
    ├── tool_gateway/
    ├── execution_service/
    ├── monitoring_service/
    ├── reporting_service/
    ├── scheduling_service/
    ├── domain/
    └── shared/

config/
├── models/
├── prompts/
├── risk/
└── runtime/

infra/
tests/
docs/

## Runtime Responsibilities

LangGraph:

- Meeting execution
- Agent interactions
- Voting
- Discussion flow

Temporal:

- Research ingestion
- Monitoring
- Scheduling
- Reporting
- Embedding generation
- Simulations

## Data Layer

- PostgreSQL
- pgvector
- KeyDB

## Frontend

Primary experience:
Meeting Room

Features:

- Live discussion
- Agent status
- Tool activity
- Live votes
- Confidence changes
- Decisions
- Costs

State management:

- Zustand

## Providers

Supported:

- OpenAI
- GitHub Models

## Testing

- Unit
- Integration
- Simulation

Simulation modes:

- Historical replay
- Paper trading

## Deployment

Local workstation using Docker.

Core services:

- PostgreSQL
- KeyDB
- Temporal
- Langfuse
- Backend
- Frontend

## Primary Success Metric

Portfolio Returns

## Build Order

1. Database
2. API Gateway
3. Agent Runtime
4. Meeting Service
5. Frontend Meeting Room
6. Memory Service
7. Tool Gateway
8. Research Ingestion
9. Reporting
10. Paper Trading
11. Live Trading
12. Monitoring
13. Agent Evolution
