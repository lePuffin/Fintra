# Fintra Live Trading Operations Runbook

Status: Drafted for operator use.

## Scope

This runbook defines operator actions for live-trading halts, broker rejection spikes, and recovery.

## Trigger Conditions

- Kill-switch engagement request from Risk/Operations
- Broker connectivity instability or sustained order rejections
- Elevated 5xx/readiness failures tied to trading paths

## Immediate Actions

1. Engage kill-switch with a reason code.
2. Confirm new order submissions are blocked.
3. Notify stakeholders: Engineering, Risk/Compliance, Operations.
4. Preserve recent logs and correlation IDs for incident review.

## Kill-Switch Procedure

1. Set the runtime halt condition and record rationale.
2. Verify blocked submissions from both paper/live paths.
3. Confirm no new `trade.submitted` events are accepted while engaged.

## Incident Triage

1. Validate backend health endpoints (`/health`, `/ready`, `/metrics`).
2. Check broker integration status and rejected order reasons.
3. Review correlated events (`trade.submitted`, `trade.rejected`, `trade.executed`).
4. Review `fintra.langfuse` runtime events (`tool.trace`, `agent.cost`) for anomalies.

## Recovery Procedure

1. Stabilize infrastructure and broker connectivity.
2. Reset kill-switch only after Risk/Operations approval.
3. Submit a low-risk validation trade flow in paper mode, then live mode if approved.
4. Verify reconciliation reports are clean.
5. Record incident summary and preventive actions.

## Escalation Path

1. Operations On-Call
2. Backend Engineer On-Call
3. Risk/Compliance Lead
4. Product Owner
