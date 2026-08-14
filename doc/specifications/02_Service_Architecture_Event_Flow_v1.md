# Digital Investment Firm

# Service Architecture & Event Flow Specification v1.0

Status: Approved

## Runtime Principles

- Round-table meetings
- Full meeting history visible to all participants
- Final messages only persisted
- Human can interrupt at any time
- Portfolio Manager terminates meetings
- OpenAI and GitHub Models are the only supported model providers
- Automatic execution supported
- Autonomous defensive position management supported

## Meeting Runtime

Meeting Service orchestrates a committee-style discussion.

Participants:

- Research Lead
- Evaluation Lead
- Risk Officer
- Portfolio Manager

Future roles:

- Macro Economist
- ETF Specialist
- Options Specialist
- Custom roles

Rules:

- Anyone may speak
- Anyone may interrupt
- Anyone may vote
- Portfolio Manager decides final outcome

## Streaming Model

Frontend receives:

- token_stream
- agent_message
- tool_call_started
- tool_call_finished
- vote_submitted
- meeting_started
- meeting_finished
- decision_created
- trade_submitted
- trade_executed
- monitoring_alert

These are runtime stream message names used on the websocket channel.

They are transport-level stream labels, not replacements for the canonical event catalog names.

decision_created carries a DecisionType.

trade_submitted and trade_executed carry both TradeAction and resulting ThesisStatus.

WebSocket is mandatory.

## Human Intervention

Managing Partner may:

- Interrupt discussion
- Request additional analysis
- Force tool usage
- Request reevaluation
- Ask the Portfolio Manager to make a final decision

Allowed at any point.

## Research Ingestion Service

Mode:

Hybrid

Sources:

- SEC
- News feeds
- Earnings reports
- Earnings transcripts
- Watchlists

Strategy:

Store only relevant information.

Pipeline:

Source
→ Normalization
→ Classification
→ Relevance Scoring
→ Fact Extraction
→ Embedding
→ Knowledge Base

## Opportunity Discovery

Sources:

- User submissions
- Watchlists
- Autonomous discovery

Research Lead may create ideas automatically.

## Budget Governance

Each meeting has:

- Token budget
- Cost budget
- Tool budget

If budget exhausted:

Portfolio Manager decides:

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

the outcome.

## Tool Layer

Tool execution:

Direct invocation

No approval layer.

Tool categories:

- MCP servers
- Market data
- SEC access
- Financial analysis
- Code execution
- Knowledge retrieval

MCP servers are first-class platform components.

## Execution Layer

Trading modes:

- Disabled
- Paper
- Live

Live trading:

Automatic execution allowed.

Flow:

Decision
→ Risk Validation
→ Order Creation
→ Broker Submission
→ Execution Tracking

## Monitoring Service

Mode:

Hybrid

Triggers:

- Scheduled reviews
- Price alerts
- News alerts
- Earnings alerts
- SEC filing alerts

Capabilities:

- Reduce position
- Exit position
- Create review meeting

Restrictions:

- May only reduce or exit positions during governance-defined critical conditions
- May not open or increase positions

## Memory Architecture

Shared Memory

Contains:

- Knowledge base
- Theses
- Reports
- Facts
- Lessons learned

Personal Memory

Per agent:

- Historical performance
- Prior conclusions
- Feedback
- Behavioral adjustments

## Agent Evolution

Mechanisms:

- Prompt updates
- Performance feedback
- Automatic replacement

Replacement flow:

Review
→ Suspension
→ New Agent Creation
→ Onboarding

## Multi-Model Support

Supported:

Research Lead:
    OpenAI / GitHub Models

Evaluation Lead:
    OpenAI / GitHub Models

Risk Officer:
    OpenAI / GitHub Models

Portfolio Manager:
    OpenAI / GitHub Models

Mixed-provider meetings supported.

## Failure Recovery

Strategy:

Retry
→ Fallback Model
→ Failure Event

Meeting continues whenever possible.

## Reporting

Generated after meeting completion.

Includes:

- Executive summary
- Discussion summary
- Votes
- Confidence
- Costs
- Sources
- Decision
- Execution outcome

Formats:

- Markdown
- JSON

## Event Architecture

All major actions create events.

Examples:

- governance.policy_updated
- agent.replaced
- research.discovery_candidate_created
- thesis.created
- meeting.started
- agent.message_created
- agent.vote_cast
- meeting.decision_created
- trade.submitted
- trade.executed
- portfolio.position_opened
- portfolio.position_closed
- evaluation.meeting_completed

Runtime decisions use DecisionType.

Execution and portfolio events carry TradeAction and resulting ThesisStatus when applicable.

## Service Architecture

Frontend (React)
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

Additional Services:

Research Ingestion Service
Monitoring Service
Reporting Service
Scheduling Service
Memory Service

## Recommended Implementation Order

1. PostgreSQL + Alembic
2. FastAPI Gateway
3. Meeting Service
4. Agent Runtime
5. WebSocket Streaming
6. Memory Service
7. Research Ingestion Service
8. Reporting Service
9. Paper Broker
10. Monitoring Service
11. Live Brokers
12. Agent Evolution

End of Specification
