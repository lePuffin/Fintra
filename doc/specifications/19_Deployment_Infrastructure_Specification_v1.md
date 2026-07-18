
# Digital Investment Firm
# Deployment & Infrastructure Specification v1.0

Status: Approved

## Philosophy

Operational simplicity is prioritized during initial development.

Capital protection always overrides all other infrastructure concerns.

---

## Repository Strategy

Monorepo architecture.

Structure:

/apps
/packages

---

## Workspace Layout

/apps

- frontend
- api-gateway
- meeting-service
- research-ingestion-service
- portfolio-service
- execution-service
- tool-gateway
- memory-service

/packages

- domain
- contracts
- database
- observability
- governance
- testing

---

## Python Package Management

Use:

- UV
- UV Workspaces

Required across all Python services.

---

## Frontend Package Management

Use:

- npm
- npm Workspaces

---

## Container Strategy

Every service runs in a dedicated container.

Service boundaries remain explicit.

---

## Development Environment

Hybrid strategy:

- Native local development
- Docker Compose full stack

Supports rapid iteration and realistic integration testing.

---

## Temporal Deployment

Dedicated service.

Not embedded.

---

## PostgreSQL Deployment

Dedicated service.

PostgreSQL is the primary source of truth.

---

## KeyDB Deployment

Responsibilities:

- Cache
- Pub/Sub

Both are first-class use cases.

---

## Event Bus

Initial implementation:

- KeyDB Pub/Sub

Architecture remains replaceable.

---

## Langfuse Deployment

Self-hosted deployment.

Integrated into observability platform.

---

## Reverse Proxy

Ingress layer:

- Nginx

Used for:
- API routing
- WebSocket routing
- TLS termination

---

## Environment Strategy

Supported environments:

- Development
- Test
- Staging
- Production

Environment isolation required.

---

## Configuration System

Configuration stored using OKF files.

Supports:

- Inheritance
- Overrides
- Environment-specific values

---

## Database Migrations

Use:

- Alembic

Migration history is versioned.

---

## Backup Strategy

Back up:

- PostgreSQL
- KeyDB
- Configuration files
- Reports

Backup procedures documented.

---

## Disaster Recovery

Initial approach:

- Manual recovery

Future automation allowed.

---

## CI/CD

GitHub Actions required.

Continuous Integration validates:

- Unit tests
- Integration tests
- Contracts
- Formatting
- Typing
- Build validation

Continuous Delivery supports automated deployment workflows.

---

## Release Process

Supports:

- Automated GitHub Actions pipelines
- Manual approval gates

Human approval required for production releases.

---

## Service Health

Every service exposes:

- /health
- /metrics

Required.

---

## Scaling Strategy

Architecture supports:

- Single instance deployments
- Horizontal scaling

Future growth supported.

---

## Storage Strategy

Hybrid model:

Metadata:
- PostgreSQL

Files:
- Filesystem

Examples:

- Reports
- Exported artifacts

---

## Hardware Assumptions

Assume:

- CPU available
- GPU available

GPU acceleration supported when available.

---

## Model Provider Support

Supported:

- OpenAI
- GitHub Models
- Local Models

Provider abstraction mandatory.

---

## Service Architecture

Deployment model:

Modular Monolith

Services remain independently deployable.

---

## Cloud Portability

Architecture must support migration to:

- AWS
- Azure
- GCP

Avoid provider lock-in.

---

## Data Retention

Retention policies are configurable per data type.

Examples:

- Meetings
- Reports
- Events
- Conversations
- Traces

---

## Network Security

Internal services operate on authenticated networks.

Zero-trust principles preferred.

---

## Source of Truth

Primary source of truth:

PostgreSQL

Caches and workflows reconcile to database state.

---

## Infrastructure as Code

Required.

Infrastructure definitions must be version controlled.

---

## Graceful Shutdown

All services must support:

- Graceful shutdown
- Workflow preservation
- State consistency

Mandatory.

---

## Startup Validation

Before startup validate:

- Database connectivity
- KeyDB connectivity
- Temporal connectivity
- Configuration validity

Fail fast on errors.

---

## Air-Gapped Capability

Architecture supports:

- Local models
- Local databases
- Local execution

Cloud independence is possible.

---

## Infrastructure Priorities

Priority order:

1. Capital Protection
2. Correctness
3. Observability
4. Security
5. Performance
6. Convenience

---

## Operational Principles

1. PostgreSQL is the source of truth.
2. Services communicate through defined contracts.
3. Infrastructure remains portable.
4. Every deployment is observable.
5. Every deployment is testable.
6. Every deployment is recoverable.
7. Capital protection overrides all infrastructure decisions.

End of Document
