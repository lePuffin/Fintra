# Digital Investment Firm (DIF)

## Master Architecture, Governance & Domain Specification v0.1

Status: Approved Planning Baseline

This master specification merges the previously separate v0.1, v0.2, and v0.3 master documents into a single baseline.

## Vision

An autonomous digital investment firm composed of AI employees that collaborate, debate, learn from historical decisions, maintain institutional memory, generate auditable reports, and eventually execute trades through broker integrations.

The system is a virtual company, not a chatbot.

---

# Core Objectives

- Simulate a realistic investment firm.
- Human-in-the-loop moderation.
- Persistent organizational knowledge.
- Auditable investment decisions.
- Paper and live trading support.
- Cost tracking per employee, meeting, and model.
- Fully configurable architecture.
- Provider-independent model abstraction with an approved-provider baseline.
- Separation of business logic, provider integration, governance, and execution.

---

# User Model

Single-user platform.

Role:

Managing Partner

Capabilities:

- Start meetings
- Interrupt meetings
- Request research
- Submit investment ideas
- Ask follow-up questions
- Force tool usage
- Request reevaluation
- Ask the Portfolio Manager to make a final decision
- Override decisions
- Enable or disable live trading
- Modify governance and configuration

Ultimate authority remains with the human user.

---

# AI Employees

## Research Lead

Bias: Optimistic

Mission:

Discover opportunities and build investment theses.

Responsibilities:

- Discover opportunities
- Build investment theses
- Analyze fundamentals
- Gather evidence
- Defend opportunities

Cannot:

- Execute trades
- Modify governance

---

## Evaluation Lead

Bias: Neutral

Mission:

Validate claims and verify evidence.

Responsibilities:

- Validate claims
- Verify evidence
- Challenge assumptions
- Assess thesis quality
- Detect weak arguments

Cannot:

- Execute trades
- Modify governance

---

## Risk Officer

Bias: Pessimistic

Mission:

Protect capital.

Responsibilities:

- Identify downside scenarios
- Assess portfolio risk
- Assess concentration risk
- Assess macroeconomic risk

Cannot:

- Execute trades
- Modify governance

---

## Portfolio Manager

Bias: Pragmatic

Mission:

Allocate capital and make final decisions.

Responsibilities:

- Resolve disagreements
- Review discussion
- Determine position sizing
- Decide final meeting outcomes
- Prepare execution requests

Can:

- Submit execution requests
- Close meetings

Cannot:

- Bypass risk controls

---

# Governance Constitution

## Speaking Rights

Anyone may speak.

## Interruption Rights

Anyone may interrupt.

## Voting Rights

Everyone may vote except the Chairman role when present.

Allowed votes:

- Strong Buy
- Buy
- Hold
- Sell
- Strong Sell

Votes are advisory.

## Executive Authority

Portfolio Manager has final authority on meeting outcomes and meeting closure.

Research, Evaluation, Risk, and Chairman roles provide recommendations and process control.

## Meeting Termination

Meetings terminate when the Portfolio Manager issues a final decision.

Timeouts and human intervention may escalate to the Portfolio Manager, but do not themselves close the meeting.

## Confidence System

### Agent Confidence

Each employee produces an independent confidence score.

### Firm Confidence

Calculated by configurable confidence algorithms and stored permanently.

## Position Sizing

Portfolio Manager proposes sizing.

Hard limits are enforced independently.

Example:

risk_limits:

  max_position_size: 5%

  max_sector_exposure: 25%

  max_daily_risk: 2%

No agent may bypass limits.

## Employee Review & Replacement

Configuration:

employee_review:

  evaluation_window: 20 meetings

  max_policy_violations: 3

  max_failed_tasks: 5

Process:

Employee Review
↓
Performance Assessment
↓
Suspension
↓
Replacement Generation
↓
Onboarding

Replacement may use different prompts or models within the approved provider baseline.

---

# Meeting System

## Trigger Types

### Manual

User initiated.

### Scheduled

Cron-based.

Examples:

- Daily review
- Weekly committee
- Monthly strategy review

### Event Driven

Automatically triggered by:

- Earnings releases
- SEC filings
- Major news
- Portfolio events

## Meeting Phases

1. Research Presentation
2. Evaluation Review
3. Risk Review
4. Open Committee Discussion
5. Portfolio Decision
6. Execution Request
7. Report Generation
8. Memory Update

Default:

max_rounds = 5

Configurable.

## Meeting Outcomes

Meetings may update thesis status and may produce a final DecisionType.

DecisionType:

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

Meaning:

- BUY: Open or increase long position
- SELL: Reduce or close long position
- SHORT: Open or increase short position
- COVER: Reduce or close short position
- HOLD: Keep thesis active without action
- DROP: Reject thesis

If budget is exhausted, the Portfolio Manager decides the outcome from the decision set:

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

Research and decision progression is represented through thesis status transitions, not through meeting_type.

---

# Thesis Lifecycle

Long-lived workflow.

States:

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

# Research Ingestion Service

Dedicated subsystem.

Purpose:

Acquire and normalize investment knowledge before agents consume it.

Responsibilities:

- Fetch SEC filings
- Fetch earnings reports
- Fetch earnings transcripts
- Fetch financial statements
- Fetch news
- Normalize documents
- Tag entities
- Generate embeddings
- Store knowledge

Sources:

- SEC
- Yahoo Finance
- Reuters
- MarketWatch
- Seeking Alpha
- Future approved sources

Output:

Knowledge Base

Agents never directly ingest raw data streams.

---

# Investment Knowledge System

## Organizational Memory

Knowledge belongs to the firm, not the model.

## Decision Memory

Stores:

- Decisions
- Outcomes
- Confidence
- Lessons learned

## Knowledge Base

Stores:

- Company profiles
- Sector analyses
- Investment theses
- Risk assessments
- Historical conclusions
- Atomic facts

Retrieval:

- RAG
- Vector Search
- Metadata Search

---

# Trading Authority

Execution Modes:

## Disabled

No orders.

## Paper Trading

Simulated trades.

## Live Trading

Real broker execution.

Only the Portfolio Manager may authorize trade execution.

---

# Mandatory Safety Rules

Portfolio Manager cannot bypass:

- Max position size
- Max portfolio allocation
- Max daily loss
- Stop trading thresholds

All rules are enforced by backend services.

Agents cannot disable safeguards.

Monitoring actions are defensive only:

- Reduce positions
- Close positions

Monitoring may not:

- Open positions
- Increase positions

Monitoring actions are limited to governance-defined critical conditions.

Chairman does not trade or execute portfolio changes.

---

# Reporting

Every meeting generates:

- Executive Summary
- Discussion Summary
- Bull Case
- Bear Case
- Risk Assessment
- Position Sizing
- Portfolio Decision
- Sources
- Tool Usage
- Cost Analysis

Per agent:

- Tokens In
- Tokens Out
- Cost
- Duration

Supported formats:

- Markdown
- JSON

---

# Technical Architecture

React Frontend
    ↓
API Gateway (FastAPI)
    ↓
Meeting Service
    ↓
Agent Runtime
    ↓
Tool Layer
    ↓
Execution Layer
    ↓
Persistence Layer

Technology:

- React
- TypeScript
- Vite
- Tailwind
- shadcn/ui
- FastAPI
- Pydantic
- uv
- LangGraph
- PostgreSQL
- pgvector
- LangFuse

## Frontend Layer

Responsibilities:

- Meeting room
- Live conversations
- Reports
- Cost dashboards
- Portfolio dashboard
- Governance administration

## API Gateway

Responsibilities:

- Authentication
- Authorization
- Session management
- Streaming APIs
- Meeting APIs
- Report APIs
- WebSocket routing
- Request tracing

## Meeting Service

Responsibilities:

- Meeting orchestration
- Scheduling
- Report generation
- Cost aggregation

Modules:

- Scheduler
- Meeting Manager
- Report Generator
- Cost Manager

## Agent Runtime

Technology:

- LangGraph

Employees:

- Research Lead
- Evaluation Lead
- Risk Officer
- Portfolio Manager

Responsibilities:

- Discussion orchestration
- State management
- Human interruptions

## Tool Layer

Capabilities:

- MCP servers
- Finance APIs
- Web research
- Code execution
- Knowledge retrieval

Examples:

- SEC tools
- News tools
- Polygon
- Alpha Vantage
- Custom MCP tools

## Execution Layer

Responsibilities:

- Order creation
- Risk validation
- Broker routing

Broker Interface:

Broker

Implementations:

- PaperBroker
- XTBBroker
- IBKRBroker
- AlpacaBroker

## Persistence Layer

Stores:

- Meetings
- Messages
- Reports
- Positions
- Trades
- Costs
- Knowledge
- Tool traces
- Portfolio snapshots

---

# Model Provider Abstraction

No provider is hardcoded.

Interface:

ModelProvider

Approved providers:

- OpenAIProvider
- GitHubModelsProvider

Role configuration determines model assignment.

---

# Prompt Management

No prompts in source code.

Directory:

prompts/

Examples:

research.md
evaluation.md
risk.md
portfolio.md

---

# Configuration Strategy

Everything configurable.

config/

roles/
models/
brokers/
meetings/
risk/

Examples:

- Models
- Budgets
- Risk limits
- Prompts
- Meeting settings

---

# Repository Structure

digital-investment-firm/

frontend/
backend/
meeting_service/
agent_runtime/
research_ingestion/
tool_layer/
execution_layer/
database/
prompts/
config/
reports/
docs/

---

# Approved Baseline Decisions

- Multiple portfolios supported
- Cash-account model
- Thesis versioning
- Full conversations stored
- Tool traces stored
- Orders and executions separated
- Performance metrics stored
- Policy and performance reviews
- Multiple position entries
- Broker-account linkage
- Markdown and JSON reports
- Cost tracking by meeting, model, and agent
- Portfolio snapshots retained
- Master security catalog
- Watchlists supported
- Multi-security theses
- Dynamic meeting participants
- Constitution versioning planned

---

# MVP Scope

Supported Assets:

- Stocks
- ETFs

Supported Modes:

- Manual
- Scheduled
- Event Driven

Supported Employees:

- Research Lead
- Evaluation Lead
- Risk Officer
- Portfolio Manager

Memory:

- Persistent

Execution:

- Paper trading first
- Live trading later

End of master specification.
