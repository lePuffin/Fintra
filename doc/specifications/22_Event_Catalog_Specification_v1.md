# Digital Investment Firm

# Event Catalog Specification v1.0

Status: Approved

## Purpose

Define all first-class events exchanged between services.

Events are immutable facts.

All events include:

- event_id
- event_type
- event_version
- occurred_at
- correlation_id
- causation_id
- trace_id
- actor_type
- actor_id

---

# Event Categories

## Governance Events

- governance.policy_updated
- governance.limit_updated
- governance.kill_switch_enabled
- governance.kill_switch_disabled

---

## Meeting Events

- meeting.created
- meeting.started
- meeting.paused
- meeting.resumed
- meeting.decision_created
- meeting.ended
- meeting.timeout

Producer:

- Meeting Service

Consumers:

- Agent Runtime
- Frontend
- Observability

meeting.timeout signals escalation to the Portfolio Manager and does not itself close the meeting.

---

## Agent Events

- agent.joined_meeting
- agent.left_meeting
- agent.message_created
- agent.vote_cast
- agent.interrupted
- agent.reputation_changed
- agent.replaced

Producer:

- Agent Runtime

---

## Chairman Events

- chairman.meeting_started
- chairman.requested_vote
- chairman.requested_research
- chairman.requested_risk_review

Chairman events capture process-control actions and are separate from meeting lifecycle events.

## Portfolio Manager Events

- portfolio_manager.decision_created
- portfolio_manager.meeting_closed

---

## Research Events

- research.article_ingested
- research.fact_extracted
- research.lead_created
- research.lead_rejected
- research.discovery_candidate_created

Producer:

- Research Ingestion Service

---

## Thesis Events

- thesis.created
- thesis.updated
- thesis.version_created
- thesis.status_changed
- thesis.archived

Status examples:

- DISCOVERED
- RESEARCHING
- UNDER_REVIEW
- APPROVED
- REJECTED
- HOLD
- ACTIVE
- CLOSED
- ARCHIVED

enum ThesisStatus:

- DISCOVERED
- RESEARCHING
- UNDER_REVIEW
- APPROVED
- REJECTED
- HOLD
- ACTIVE
- CLOSED
- ARCHIVED

---

## Memory Events

- memory.fact_created
- memory.fact_updated
- memory.fact_linked
- memory.consolidated
- memory.retrieved

Producer:

- Memory Service

---

## Portfolio Events

- portfolio.created
- portfolio.updated
- portfolio.position_opened
- portfolio.position_increased
- portfolio.position_reduced
- portfolio.position_closed
- portfolio.position_monitored
- portfolio.exposure_changed

Producer:

- Portfolio Service

Example payload fields:

- event_id
- thesis_id
- portfolio_id
- position_id
- decision_type
- trade_action
- resulting_thesis_status
- quantity
- price
- occurred_at

Examples:

portfolio.position_opened

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: ACTIVE

portfolio.position_reduced

- decision_type: SELL
- trade_action: SELL
- resulting_thesis_status: ACTIVE

portfolio.position_closed

- decision_type: COVER
- trade_action: COVER
- resulting_thesis_status: CLOSED

portfolio.position_monitored

- decision_type: HOLD
- trade_action: null
- resulting_thesis_status: ACTIVE

portfolio.exposure_changed

- decision_type: HOLD
- trade_action: null
- resulting_thesis_status: ACTIVE

---

## Risk Events

- risk.limit_warning
- risk.limit_breach
- risk.position_rejected
- risk.emergency_action_triggered

Producer:

- Risk Engine

---

## Trading Events

- trade.proposed
- trade.approved
- trade.rejected
- trade.submitted
- trade.executed
- trade.partially_filled
- trade.cancelled
- trade.failed

Producer:

- Execution Service

Trade events use:

enum TradeAction:

- BUY
- SELL
- SHORT
- COVER

Meeting and portfolio decision events use:

enum DecisionType:

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

Example payload fields:

- event_id
- order_id
- thesis_id
- portfolio_id
- decision_type
- trade_action
- resulting_thesis_status
- quantity
- price
- execution_status
- occurred_at

Examples:

trade.submitted

- decision_type: SHORT
- trade_action: SHORT
- resulting_thesis_status: ACTIVE

trade.executed

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: ACTIVE

trade.rejected

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: UNDER_REVIEW

---

## Broker Events

- broker.connected
- broker.disconnected
- broker.order_acknowledged
- broker.order_rejected
- broker.dividend_received
- broker.split_processed
- broker.cash_movement

Producer:

- Broker Adapter

Example payload fields:

- event_id
- broker_order_id
- order_id
- thesis_id
- portfolio_id
- decision_type
- trade_action
- resulting_thesis_status
- broker_status
- occurred_at

Examples:

broker.order_acknowledged

- decision_type: SELL
- trade_action: SELL
- resulting_thesis_status: ACTIVE

broker.order_rejected

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: UNDER_REVIEW

broker.dividend_received

- broker_status: dividend_received

broker.split_processed

- broker_status: split_processed

broker.cash_movement

- broker_status: cash_movement

---

## Cost Events

- cost.message_recorded
- cost.tool_recorded
- cost.meeting_recorded
- cost.budget_warning
- cost.budget_exceeded

Producer:

- Observability Layer

---

## Reputation Events

- reputation.increased
- reputation.decreased
- reputation.review_required

Producer:

- Evaluation Service

---

## Evaluation Events

- evaluation.meeting_completed
- evaluation.thesis_completed
- evaluation.position_completed
- evaluation.agent_scored

---

## Workflow Events

- workflow.started
- workflow.completed
- workflow.failed
- workflow.timeout
- workflow.resumed

Producer:

- Temporal

---

## Security Events

- security.login_failed
- security.permission_denied
- security.tool_blocked
- security.trade_blocked

Producer:

- Security Layer

---

## Operational Events

- incident.created
- incident.updated
- incident.resolved

Severity:

- INFO
- WARNING
- ERROR
- CRITICAL

---

## Frontend Realtime Events

WebSocket events:

- ws.meeting_message
- ws.vote_update
- ws.agent_status
- ws.tool_activity
- ws.cost_update
- ws.meeting_complete

These websocket topics are frontend delivery channels for underlying domain events.

Examples:

- meeting.started may be delivered on ws.meeting_message
- meeting.decision_created may be delivered on ws.meeting_complete
- agent.vote_cast may be delivered on ws.vote_update

---

# Event Versioning

Rules:

1. Events are immutable.
2. Event names never change.
3. Breaking changes require a new version.
4. Consumers must tolerate unknown fields.

---

# Event Storage

Persist all business events.

Retention determined by policy.

Auditability required.

---

# Correlation Strategy

Every event links to:

- Meeting
- Thesis
- Agent
- Portfolio
- Workflow

when applicable.

---

# Source of Truth

Events describe state changes.

PostgreSQL remains the authoritative state store.

---

# Guiding Principles

1. Events are immutable.
2. Events are auditable.
3. Events are versioned.
4. Events are traceable.
5. Events drive observability.
6. Events enable autonomy.
7. Events never replace database truth.

End of Document
