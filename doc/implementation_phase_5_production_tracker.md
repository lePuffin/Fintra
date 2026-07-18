# Fintra Phase 5 Tracker: Production Readiness and Live Trading

Status: Planned

Purpose:

Move from a local vertical slice to a deployable multi-service system with observability, CI, environment strategy, paper-trading readiness, and controlled live-trading readiness.

Primary goal:

Make the system operable, testable, and safe outside a single local developer environment.

## Exit Criteria

- service boundaries are reflected in repo and runtime structure
- CI validates contracts, tests, lint, typing, and build paths
- observability and cost metrics are wired
- paper-trading flow works in a composed environment
- live-trading enablement remains gated and auditable

## Milestone 1: Repository and Service Decomposition

- [ ] `P5-T01` Split the single backend slice into service-aligned applications where needed
- [ ] `P5-T02` Introduce shared packages for contracts, database, governance, and testing at repo level
- [ ] `P5-T03` Add local composition for multi-service development

## Milestone 2: Infrastructure and Environment

- [ ] `P5-T04` Add Docker Compose stack for development and test
- [ ] `P5-T05` Add PostgreSQL-backed runtime path and migration flow
- [ ] `P5-T06` Add KeyDB or equivalent event-bus/cache path
- [ ] `P5-T07` Add environment configuration layering and secrets handling

## Milestone 3: Observability and Operations

- [ ] `P5-T08` Add structured logging and trace propagation across services
- [ ] `P5-T09` Add Langfuse instrumentation where AI/runtime behavior matters
- [ ] `P5-T10` Add Prometheus metrics and health endpoints for services
- [ ] `P5-T11` Add dashboard definitions or dashboard seed documentation

## Milestone 4: CI and Delivery

- [ ] `P5-T12` Add GitHub Actions for tests, lint, typing, and migration checks
- [ ] `P5-T13` Add integration workflow for service composition smoke tests
- [ ] `P5-T14` Add artifact or image build validation

## Milestone 5: Paper and Live Trading Readiness

- [ ] `P5-T15` Add paper-broker adapters and reconciliation tests
- [ ] `P5-T16` Add kill-switch and runtime enablement checks to live-execution path
- [ ] `P5-T17` Add incident, rejection, and recovery workflow tests
- [ ] `P5-T18` Add explicit live-trading rollout checklist document

## Milestone 6: Final Quality Gates

- [ ] `P5-T19` Run end-to-end composed environment validation
- [ ] `P5-T20` Run failure-mode validation for broker loss, timeout, and policy rejection
- [ ] `P5-T21` Freeze contracts for the first external or production-facing release candidate

## Suggested Execution Order

1. `P5-T01` to `P5-T03`
2. `P5-T04` to `P5-T07`
3. `P5-T08` to `P5-T11`
4. `P5-T12` to `P5-T14`
5. `P5-T15` to `P5-T21`

## Parallelizable Work

- CI work can begin as soon as service boundaries are stable
- observability work can overlap with environment setup once service entrypoints are established

## Release Gate

Do not enable live trading until:

- paper-trading reconciliation is passing
- kill-switch behavior is tested
- policy enforcement is observable
- operator recovery procedures are documented
