# Fintra Production Specification Readiness Audit

Status: Current
Date: 2026-07-30

## Summary

The current document set is sufficient to guide a from-scratch build of the Fintra private production application, provided the implementation follows `doc/production_build_brief.md` as the controlling document.

The documents define the major product surfaces, contracts, schema, event vocabulary, runtime architecture, service architecture, frontend scope, monitoring, reporting, deployment posture, governance, security, broker execution, tool integrations, evaluation, benchmarking, knowledge graph, and organizational evolution.

Historical phase documents should be treated as context only. They should not constrain scope. Implementation should build the complete system target in dependency order.

## Important Repository Finding

At the time of this audit, the visible workspace contains `doc/`, `scripts/`, `README.md`, `docker-compose.yml`, `.gitignore`, and `LICENSE`, but does not contain the referenced `apps/` source tree.

This means the documents are adequate as a blueprint for a from-scratch build, but the repository is not currently complete as an implementation workspace unless the application source tree is restored or regenerated.

## Aligned Areas

- Product target: private operator application, not a public marketing site.
- Deployment target: Docker Compose production candidate first.
- State model: PostgreSQL is the authoritative platform state store.
- Event model: domain event names are catalog-style lowercase names; API DTO names and `ws.*` topics are separate layers.
- Decision model: `DecisionType`, `TradeAction`, and `ThesisStatus` are defined consistently.
- Runtime target: real LangGraph production path with deterministic fallback only for local/test.
- Workflow target: Temporal or equivalent durable workflows.
- Trading posture: paper and broker sandbox first; live trading disabled by default.
- Security posture: OIDC-ready, MFA/step-up for sensitive actions, deny-by-default permissions.
- Provider posture: provider abstraction with real, mock, and deterministic modes.
- Observability posture: health/readiness/version/services/metrics endpoints, logs, traces, dashboards, alerts, and incident handling.

## Decisions Still Needed Before True Production Go-Live

These do not block starting implementation, but they must be resolved before production go-live:

- Production domain name and TLS certificate strategy.
- OIDC provider and tenant details.
- MFA/step-up claim semantics from the chosen identity provider.
- Secret manager choice, if `.env` is not acceptable for production.
- Real model provider accounts and approved model list.
- Real news, filings, fundamentals, and market data provider accounts.
- Broker choice and broker sandbox credentials.
- Broker production credentials, only after sandbox validation.
- RPO/RTO targets and backup storage location.
- Exact retention periods for traces, messages, reports, facts, and events.
- Operational alert destinations.
- Risk/compliance sign-off process.
- Whether Kubernetes or a cloud app platform is required after the Docker Compose production candidate.

## Environment Template

The root `.env.production.example` file lists the credentials and runtime settings needed to begin sourcing API keys, tokens, domains, and operational settings.

No real secret values should be committed.

## Build Readiness Judgment

Ready to start from-scratch implementation:

Yes.

Ready to enable live trading in production:

No. Live trading must remain disabled until all safety, broker, observability, fault-injection, and sign-off gates are satisfied.

End of Document
