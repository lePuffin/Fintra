# Fintra Live Trading Rollback Plan

Status: Drafted and ready for rehearsal.

## Rollback Triggers

- Reconciliation discrepancies exceed threshold
- Broker connectivity remains unstable beyond incident SLO
- Unexpected decision/execution behavior in production

## Rollback Objectives

- Stop live trade execution immediately
- Preserve auditability and event history
- Return to stable paper-only mode

## Rollback Steps

1. Engage kill-switch and set `LIVE_TRADING_ENABLED=false`.
2. Deploy previous known-good backend image.
3. Run database migration safety check (no destructive rollback unless approved).
4. Validate `/health`, `/ready`, `/metrics` on rolled-back version.
5. Run paper-trading validation and reconciliation checks.
6. Keep live mode disabled until incident retrospective is complete.

## Data and Audit Handling

- Preserve all order, execution, and event records.
- Capture correlated event IDs and request IDs used during incident window.
- Archive logs from backend and observability pipeline.

## Acceptance to Exit Rollback

- Backend quality gates pass on rollback branch/build.
- Paper mode confirms stable submit/reject/fill paths.
- Risk/Compliance and Operations sign off before any re-enable action.
