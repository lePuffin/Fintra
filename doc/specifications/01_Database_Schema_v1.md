# Digital Investment Firm
## Database Schema Design v1.0

# Core Tables

## users
- id (PK)
- name
- role
- created_at

## constitutions
- id (PK)
- version
- markdown_content
- active
- created_at

# Portfolio Domain

## portfolios
- id (PK)
- name
- description
- base_currency
- created_at

## broker_accounts
- id (PK)
- portfolio_id (FK)
- broker_type
- account_identifier
- mode (paper/live)
- created_at

## cash_transactions
- id (PK)
- portfolio_id (FK)
- type (deposit/withdrawal)
- amount
- timestamp

## portfolio_snapshots
- id (PK)
- portfolio_id (FK)
- total_value
- cash_available
- cash_reserved
- pnl
- snapshot_date

# Market Domain

## securities
- id (PK)
- ticker
- name
- exchange
- currency
- sector
- industry
- asset_type

## watchlists
- id (PK)
- name
- description

## watchlist_items
- watchlist_id (FK)
- security_id (FK)

# Idea & Thesis Domain

## ideas
- id (PK)
- source_type
- title
- description
- status
- created_at

## theses
- id (PK)
- portfolio_id (FK)
- current_version
- status
- created_at

## thesis_versions
- id (PK)
- thesis_id (FK)
- version_number
- direction
- confidence
- thesis_markdown
- created_at

## thesis_securities
- thesis_id (FK)
- security_id (FK)

# Meetings

## meetings
- id (PK)
- portfolio_id (FK)
- constitution_id (FK)
- meeting_type
- trigger_type
- status
- started_at
- ended_at

## meeting_participants
- id (PK)
- meeting_id (FK)
- participant_role
- model_name

## meeting_messages
- id (PK)
- meeting_id (FK)
- participant_id (FK)
- content
- message_type
- created_at

## meeting_votes
- id (PK)
- meeting_id (FK)
- participant_id (FK)
- vote
- confidence

## meeting_decisions
- id (PK)
- meeting_id (FK)
- action
- confidence
- position_size
- rationale

# Research & Knowledge

## sources
- id (PK)
- source_type
- title
- url
- publication_date

## documents
- id (PK)
- source_id (FK)
- content
- metadata_json

## facts
- id (PK)
- security_id (FK)
- source_id (FK)
- fact_text
- confidence
- created_at
- updated_at

## knowledge_entries
- id (PK)
- category
- title
- content
- created_at

## embeddings
- id (PK)
- knowledge_entry_id (FK)
- embedding VECTOR

# Trading

## positions
- id (PK)
- portfolio_id (FK)
- security_id (FK)
- thesis_id (FK)
- status

## position_entries
- id (PK)
- position_id (FK)
- quantity
- price
- timestamp

## orders
- id (PK)
- broker_account_id (FK)
- position_id (FK)
- order_type
- side
- quantity
- status
- created_at

## executions
- id (PK)
- order_id (FK)
- quantity
- execution_price
- executed_at

# Reporting

## reports
- id (PK)
- meeting_id (FK)
- markdown_content
- json_content
- created_at

# Costs & Observability

## agent_costs
- id (PK)
- meeting_id (FK)
- participant_id (FK)
- model_name
- input_tokens
- output_tokens
- cost
- duration_ms

## meeting_costs
- id (PK)
- meeting_id (FK)
- total_cost

## tool_traces
- id (PK)
- meeting_id (FK)
- participant_id (FK)
- tool_name
- request_payload
- response_payload
- timestamp

# Performance

## performance_metrics
- id (PK)
- portfolio_id (FK)
- sharpe_ratio
- sortino_ratio
- max_drawdown
- win_rate
- profit_factor
- cagr
- calculated_at

# Employee Governance

## agent_reviews
- id (PK)
- participant_role
- review_period_start
- review_period_end
- policy_violations
- failed_tasks
- performance_score
- outcome

# Recommended Indexes

- securities(ticker)
- facts(security_id)
- meetings(started_at)
- orders(status)
- positions(portfolio_id)
- thesis_versions(thesis_id, version_number)
- agent_costs(meeting_id)
- portfolio_snapshots(portfolio_id, snapshot_date)

# Append-Only Tables

- meeting_messages
- meeting_votes
- tool_traces
- executions
- reports
- portfolio_snapshots

# Mutable Tables

- positions
- orders
- theses
- broker_accounts
- performance_metrics
