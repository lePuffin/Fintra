# Digital Investment Firm

# Database Schema V2 Technical Design

Status: Implementation Ready

## Global Standards

### Primary Keys

All tables use:

UUID

### Timestamps

Use:

- created_at
- updated_at

UTC only.

### Soft Delete

Important entities:

- portfolios
- theses
- meetings
- reports
- agents

contain:

deleted_at

### Database

PostgreSQL 17+

Extensions:

- pgvector
- pgcrypto

---

# PostgreSQL Enums

## meeting_type

- opportunity
- monitoring
- exit
- portfolio_review
- strategy

Research-stage versus decision-stage semantics are derived from outcomes and thesis status transitions, not from meeting_type.

## trigger_type

- manual
- scheduled
- event

## vote_type

- strong_buy
- buy
- hold
- sell
- strong_sell

## decision_type

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

## trade_action

- BUY
- SELL
- SHORT
- COVER

## order_status

- pending
- submitted
- partially_filled
- filled
- cancelled
- rejected

## broker_mode

- paper
- live

## agent_status

- active
- suspended
- terminated

---

# Governance

## users

PK id

Fields:

- name
- role

## constitutions

PK id

Fields:

- version
- markdown_content
- active

## roles

PK id

Fields:

- name
- description

Examples:

- Research Lead
- Evaluation Lead
- Risk Officer
- Portfolio Manager

## agents

PK id

FK role_id

Fields:

- name
- model_name
- model_version
- prompt_version
- status
- hired_at
- terminated_at
- termination_reason

## agent_reviews

PK id

FK agent_id

Fields:

- review_period_start
- review_period_end
- policy_violations
- failed_tasks
- performance_score
- outcome

---

# Market Domain

## securities

PK id

Fields:

- ticker
- name
- exchange
- currency
- sector
- industry
- asset_type

Supported:

- stock
- etf
- crypto
- option
- forex

## watchlists

PK id

Fields:

- name
- description

## watchlist_items

PK id

FK watchlist_id
FK security_id

---

# Research Domain

## sources

PK id

Fields:

- source_type
- title
- url
- publication_date
- metadata_jsonb

## documents

PK id

FK source_id

Fields:

- content
- metadata_jsonb

## facts

PK id

FK security_id
FK source_id

Fields:

- fact_text
- confidence
- valid_from
- valid_to

## knowledge_entries

PK id

Fields:

- category
- title
- content

## embeddings

PK id

FK knowledge_entry_id

Fields:

- embedding VECTOR(3072)

Index:

HNSW

---

# Ideas & Theses

## ideas

PK id

Fields:

- source_type
- title
- description
- status

## theses

PK id

FK portfolio_id

Fields:

- status
- current_version

## thesis_versions

PK id

FK thesis_id

Fields:

- version_number
- direction
- confidence
- thesis_markdown

Unique:

(thesis_id, version_number)

## thesis_securities

PK id

FK thesis_id
FK security_id

---

# Meetings

## meetings

PK id

FK constitution_id
FK portfolio_id

Fields:

- meeting_type
- trigger_type
- status
- started_at
- ended_at

## meeting_participants

PK id

FK meeting_id
FK agent_id

## meeting_messages

PK id

FK meeting_id
FK agent_id

Fields:

- content
- message_type

Retention:

Configured externally.

Example:

retention.keep_since

## meeting_votes

PK id

FK meeting_id
FK agent_id

Fields:

- vote
- confidence

## meeting_decisions

PK id

FK meeting_id

Fields:

- action
- confidence
- position_size
- rationale

---

# Portfolio Domain

## portfolios

PK id

Fields:

- name
- description
- base_currency

Default:

EUR

## broker_accounts

PK id

FK portfolio_id

Fields:

- broker_name
- account_identifier
- mode

## cash_transactions

PK id

FK portfolio_id

Fields:

- type
- amount
- currency

## fx_conversions

PK id

FK portfolio_id

Fields:

- from_currency
- to_currency
- rate_used
- amount
- conversion_date

Stores only FX rates actually used.

## portfolio_snapshots

PK id

FK portfolio_id

Fields:

- total_value
- cash_available
- cash_reserved
- pnl
- snapshot_date

## performance_metrics

PK id

FK portfolio_id

Fields:

- sharpe_ratio
- sortino_ratio
- max_drawdown
- win_rate
- profit_factor
- cagr
- calculated_at

---

# Positions

## positions

PK id

FK portfolio_id
FK thesis_id
FK security_id

Fields:

- direction
- status

Direction:

- long
- short

## position_lots

PK id

FK position_id

Fields:

- quantity
- remaining_quantity
- entry_price
- opened_at

FIFO accounting.

---

# Trading

## orders

PK id

FK broker_account_id
FK position_id

Fields:

- action
- quantity
- order_type
- status

## executions

PK id

FK order_id

Fields:

- quantity
- execution_price
- executed_at

Supports partial fills.

---

# Reporting

## reports

PK id

FK meeting_id

Fields:

- current_version

## report_versions

PK id

FK report_id

Fields:

- version_number
- markdown_content
- json_content

---

# Observability

## tool_traces

PK id

FK meeting_id
FK agent_id

Fields:

- tool_name
- created_at

Payloads not stored.

## agent_costs

PK id

FK meeting_id
FK agent_id

Fields:

- model_name
- model_version
- input_tokens
- output_tokens
- cost
- duration_ms

## meeting_costs

PK id

FK meeting_id

Fields:

- total_cost

## langgraph_checkpoints

PK id

Fields:

- workflow_id
- checkpoint_data_jsonb

---

# Scheduling

## schedules

PK id

Fields:

- name
- cron_expression
- enabled

---

# Runtime Configuration

## risk_rules

PK id

Fields:

- max_position_size
- max_sector_exposure
- max_daily_risk

## model_configs

PK id

Fields:

- role_name
- provider
- model_name
- model_version

## prompt_versions

PK id

Fields:

- role_name
- version
- location

---

# Event Store

## events

PK id

Fields:

- event_type
- aggregate_type
- aggregate_id
- payload_jsonb
- created_at

Examples:

- governance.policy_updated
- agent.replaced
- meeting.started
- agent.vote_cast
- meeting.decision_created
- trade.submitted
- trade.executed
- portfolio.position_closed

Append-only.

---

# Recommended Indexes

securities(ticker)

facts(security_id)

meetings(started_at)

events(created_at)

orders(status)

positions(portfolio_id)

agent_costs(meeting_id)

portfolio_snapshots(portfolio_id, snapshot_date)

thesis_versions(thesis_id, version_number)

---

# Partitioning

Recommended:

meeting_messages
events
tool_traces

Partition by month.

---

# Retention

Configured externally.

Example:

retention:

  conversations:
    keep_since: "2027-01-01"

Reports:
Forever

Decisions:
Forever

Facts:
Forever

Events:
Forever

---

# SQLAlchemy Strategy

One model per table.

UUID primary keys.

Declarative mapping.

Alembic migrations.

---

# Langfuse Correlation

Every meeting contains:

- meeting_id
- langfuse_trace_id

Every tool trace contains:

- langfuse_span_id

---

End of V2 Technical Design
