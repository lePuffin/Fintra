# Fintra Live-Trading Rollout Checklist

Status: Controlled — live trading remains disabled by default (`LIVE_TRADING_ENABLED=false`).

This checklist gates the transition from paper trading to live trading. Every item
must be satisfied and signed off before `LIVE_TRADING_ENABLED` is set to `true` in a
production environment.

## 1. Environment and Configuration

- [ ] Production `DATABASE_URL` points at a managed, backed-up PostgreSQL instance
- [ ] `EVENT_BUS_URL` points at the production event bus/cache
- [ ] `FINTRA_ENV=production` and `LOG_JSON=true`
- [ ] Secrets are sourced from the platform secret manager, never committed
- [ ] `LIVE_TRADING_ENABLED` is explicitly managed and defaults to `false`

## 2. Safety Controls

- [x] Kill-switch (`KillSwitch`) is wired into the live-execution path via `TradingEnablementGate`
- [x] Kill-switch engage/reset is operable by on-call operators
- [x] Live orders are blocked when `LIVE_TRADING_ENABLED=false` (verified by test)
- [x] All trading is blocked when the kill-switch is engaged (verified by test)
- [x] Only the Portfolio Manager role can authorize execution; Chairman cannot trade

## 3. Broker Integration

- [x] Paper-broker reconciliation runs clean against expected fills
- [x] Reconciliation flags missing, rejected, and quantity-mismatched fills
- [x] Live-broker adapter implements the `BrokerAdapter` protocol (`LiveBrokerAdapter`)
- [x] Rejection handling marks orders rejected and emits `trade.rejected`
- [x] Order/fill correlation IDs are propagated for auditability (`trade.executed` carries the order id)

## 4. Observability

- [ ] `/health`, `/ready`, and `/metrics` endpoints are scraped/monitored
- [ ] Structured logs include request IDs and are shipped to the log platform
- [x] Cost metrics per meeting and per agent are visible on dashboards (seed: `doc/observability_dashboard_seed.md`)
- [x] Alerts exist for broker connectivity loss and reconciliation discrepancies (seed: `doc/alerting_rules_seed.yml`)

## 5. Delivery and CI

- [ ] Backend CI (lint, typecheck, migrations, tests) is green on the release commit
- [ ] PostgreSQL migration job is green against a real PostgreSQL service
- [x] Backend image builds successfully (validated via `docker compose up -d --build`)
- [ ] Frontend CI (lint, test, build) is green

## 6. Operational Readiness

- [x] Incident, rejection, and recovery workflows are tested
- [x] Runbook documents kill-switch procedure and escalation path (`doc/live_trading_operations_runbook.md`)
- [ ] Rollback plan is documented and rehearsed (plan documented in `doc/live_trading_rollback_plan.md`; rehearsal evidence pending)
- [x] Contracts are frozen for the release candidate (`CONTRACTS_VERSION = "1.0.0-rc1"`)

## Sign-off

- [ ] Engineering
- [ ] Risk / Compliance
- [ ] Operations
