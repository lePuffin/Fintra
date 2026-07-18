
# Digital Investment Firm
# Observability & Operations Specification v1.0

Status: Approved

## Philosophy

Observability exists to answer:

- What happened?
- Why did it happen?
- How much did it cost?
- Did it make money?
- Is the platform healthy?

State preservation and capital protection always take priority over rapid recovery.

---

## Observability Stack

Primary AI observability platform:

- Langfuse

Infrastructure observability:

- Prometheus

Both are first-class systems.

---

## Dashboard Hierarchy

Supported dashboards:

- Executive Dashboard
- Operations Dashboard
- Meeting Dashboard
- Agent Dashboard
- Thesis Dashboard
- Portfolio Dashboard
- Infrastructure Dashboard

---

## Executive Dashboard

Displays:

- Total PnL
- Portfolio performance
- Active theses
- Active meetings
- Daily costs
- Agent rankings

---

## Operations Dashboard

Displays:

- Service health
- Temporal health
- Event bus health
- Queue health
- Broker health

---

## Agent Dashboard

Per-agent metrics:

- Cost
- Reputation
- Influence
- Win rate
- Accuracy
- Recent decisions

---

## Meeting Dashboard

Per-meeting metrics:

- Cost
- Duration
- Messages
- Votes
- Tools used
- Outcome

---

## Thesis Dashboard

Per-thesis metrics:

- Confidence
- Risk
- Outcome
- PnL
- Supporting facts

---

## Portfolio Dashboard

Displays:

- Holdings
- Exposure
- Returns
- Drawdowns
- Benchmark comparisons

---

## Infrastructure Dashboard

Displays:

- CPU
- Memory
- Storage
- Network
- Service availability

---

## Cost Tracking

Track costs at:

- Meeting
- Agent
- Model
- Tool
- Thesis
- Portfolio

Cost tracking is first-class.

---

## Budget Tracking

Budgets supported:

- Meeting
- Agent
- Daily
- Portfolio
- Global

Configurable.

---

## Budget Breach Handling

Behavior configurable:

- Warn
- Stop
- Continue

Depends on policy.

---

## Workflow Monitoring

Track workflow states:

- Running
- Waiting
- Failed
- Completed

Applies to all Temporal workflows.

---

## Stuck Workflow Detection

Automatically detect:

- Long-running workflows
- Deadlocked workflows
- Timeout conditions

Generate alerts.

---

## Broker Monitoring

Track:

- Connectivity
- Latency
- Fill rate
- Rejections

---

## Model Monitoring

Track:

- Cost
- Latency
- Error rate
- Fallback usage

Per model provider.

---

## Tool Monitoring

Track:

- Usage count
- Cost
- Latency
- Failure rate

---

## Alert Severity

Supported levels:

- INFO
- WARNING
- ERROR
- CRITICAL

---

## Critical Alerts

Examples:

- Broker unavailable
- Event bus unavailable
- Kill switch activated
- Portfolio limit violation
- Trading disabled unexpectedly

---

## Operational Modes

Supported:

- NORMAL
- DEGRADED
- READ_ONLY
- EMERGENCY

Mode changes are auditable.

---

## Meeting Health Metrics

Track:

- Average duration
- Average cost
- Average messages
- Average tool calls

Historical retention required.

---

## Memory Health

Track:

- Consolidation success
- Retrieval latency
- Embedding generation
- Vector index health

---

## Research Ingestion Health

Track:

- Articles ingested
- Facts extracted
- Leads generated
- Thesis candidates generated

---

## Reputation Monitoring

Track:

- Reputation drift
- Influence drift
- Replacement candidates

---

## Incident Management

Incidents are first-class entities.

Examples:

- Broker outage
- Provider outage
- Temporal outage
- Event bus outage

Store:

- Start time
- End time
- Severity
- Impact
- Resolution

---

## Recovery Strategy

Recovery priority:

1. Preserve state
2. Validate integrity
3. Resume operations

Never prioritize speed over correctness.

---

## Historical Analysis

Every dashboard supports:

- Live mode
- Historical mode

---

## Meeting Investigation

Meeting replay is not required.

Investigation uses:

- Stored messages
- Events
- Logs
- Reports

Future replay support may be added.

---

## Metrics Retention

Operational metrics are retained historically.

Supports:

- Cost evolution
- Agent evolution
- Platform evolution

---

## Langfuse Integration

Track:

- Traces
- Generations
- Tool calls
- Costs
- Evaluations

Every significant workflow should be traceable.

---

## Event Correlation

Metrics support:

- Trace ID
- Request ID
- Meeting ID
- Thesis ID
- Agent ID

Cross-system correlation required.

---

## Auditability

Operations data must support:

- Root-cause analysis
- Incident review
- Cost review
- Performance review

---

## Principles

1. Cost visibility is mandatory.
2. Capital protection comes first.
3. Preserve state before recovery.
4. Every major workflow is observable.
5. Every major cost is attributable.
6. Historical analysis is required.
7. Incidents are first-class entities.
8. Operations must explain platform behavior.

End of Document
