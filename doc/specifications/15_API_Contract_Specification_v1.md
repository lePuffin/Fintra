
# Digital Investment Firm

# API Contract Specification v1.0

Status: Approved

## Philosophy

All system communication must occur through stable, versioned contracts.

Frontend never communicates directly with backend services.

The API Gateway is the single entry point.

---

## External API Architecture

Frontend
→ API Gateway
→ Services

Supported protocols:

- REST
- WebSocket

GraphQL not required.

---

## API Versioning

Versioning strategy:

/api/v1

Breaking changes require new API versions.

---

## Internal Communication

Internal services use:

Commands:

- REST

Events:

- Event Bus

Hybrid architecture.

---

## Gateway Responsibility

Gateway responsibilities:

- Authentication
- Authorization
- Request routing
- WebSocket routing
- Rate limiting
- Request tracing

---

## Meeting APIs

Supported operations:

- Create meeting
- Get meeting
- List meetings
- Get meeting history
- Get meeting summary
- Request portfolio-manager decision

Meeting retrieval:

Snapshot + WebSocket updates.

---

## Agent APIs

Supported operations:

- List agents
- Get agent details
- Get agent reputation
- Get agent memory summary
- Get agent performance

---

## Portfolio APIs

Supported operations:

- List portfolios
- Get portfolio
- Get positions
- Get exposure
- Get performance
- Get benchmark data

Support summary and detail endpoints.

---

## Thesis APIs

Supported operations:

- Create thesis
- Get thesis
- List theses
- Get thesis versions
- Get thesis reports
- Get thesis outcomes

Version history exposed.

## Thesis Status Enum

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

## Decision Type Enum

enum DecisionType:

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

## Trade Action Enum

enum TradeAction:

- BUY
- SELL
- SHORT
- COVER

---

## Report APIs

Supported formats:

- Markdown
- JSON

Both are first-class outputs.

---

## Search APIs

Supported domains:

- Securities
- Companies
- Theses
- Meetings
- Reports
- Facts
- Agents

Supports semantic and structured search.

---

## WebSocket Architecture

Single gateway-managed connection.

Strongly typed events.

Event naming is layered:

- Internal event bus uses domain event names such as meeting.started and meeting.decision_created.
- API DTOs use typed gateway event names such as MeetingStarted and DecisionCreated.
- Frontend realtime channels use ws.* routing topics and payload-specific stream events.

---

## Meeting Events

Supported:

- MeetingStarted
- MeetingEnded
- AgentSpoke
- AgentInterrupted
- VoteUpdated
- DecisionCreated
- ToolStarted
- ToolCompleted

DecisionCreated carries a DecisionType and may include a TradeAction when execution is required.

Mapping examples:

- meeting.started -> MeetingStarted -> ws.meeting_message
- meeting.decision_created -> DecisionCreated -> ws.meeting_complete
- agent.vote_cast -> VoteUpdated -> ws.vote_update

## Chairman Events

Supported:

- ChairmanMeetingStarted
- ChairmanRequestedVote
- ChairmanRequestedResearch
- ChairmanRequestedRiskReview

Chairman events are process-control events and are distinct from meeting lifecycle events.

---

## Agent State Events

Supported states:

- Thinking
- Researching
- Voting
- Waiting
- Reviewing

Visible to frontend.

---

## Message Streaming

Message chunk streaming.

Token-level streaming is exposed through WebSocket updates when enabled by the meeting runtime.

Frontend receives incremental message updates.

---

## Agent Message DTO

Fields:

- Message ID
- Agent ID
- Role
- Content
- Confidence
- Timestamp

Model internals are not exposed.

---

## Tool Activity Events

Supported fields:

- Tool Name
- Status
- Duration
- Cost
- Start Time
- End Time

Visible in activity stream.

---

## Portfolio Events

Supported:

- PositionOpened
- PositionIncreased
- PositionClosed
- PositionReduced
- PositionMonitored
- ExposureChanged

Example payload fields:

- Event ID
- Thesis ID
- Portfolio ID
- Position ID
- Decision Type
- Trade Action
- Resulting Thesis Status
- Quantity
- Price
- Timestamp

Examples:

PositionOpened

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: ACTIVE

PositionIncreased

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: ACTIVE

PositionReduced

- decision_type: SELL
- trade_action: SELL
- resulting_thesis_status: ACTIVE

PositionClosed

- decision_type: COVER
- trade_action: COVER
- resulting_thesis_status: CLOSED

PositionMonitored

- decision_type: HOLD
- trade_action: null
- resulting_thesis_status: ACTIVE

---

## Broker Events

Supported:

- BrokerConnected
- BrokerDisconnected
- OrderSubmitted
- OrderFilled
- OrderRejected
- DividendReceived
- SplitProcessed
- CashMovement

Example payload fields:

- Event ID
- Order ID
- Thesis ID
- Portfolio ID
- Broker Account ID
- Decision Type
- Trade Action
- Resulting Thesis Status
- Quantity
- Price
- Broker Status
- Timestamp

Examples:

BrokerConnected

- broker_status: connected

BrokerDisconnected

- broker_status: disconnected

OrderSubmitted

- decision_type: SHORT
- trade_action: SHORT
- resulting_thesis_status: ACTIVE

OrderFilled

- decision_type: COVER
- trade_action: COVER
- resulting_thesis_status: CLOSED

OrderRejected

- decision_type: BUY
- trade_action: BUY
- resulting_thesis_status: UNDER_REVIEW

---

## Event Contracts

All events are schema versioned.

Every event contains:

- Event ID
- Event Type
- Version
- Timestamp
- Correlation ID

---

## Identifier Strategy

Use UUIDs throughout the platform.

Applies to:

- Meetings
- Agents
- Theses
- Portfolios
- Reports
- Orders

---

## Pagination

Cursor-based pagination.

Required for:

- Meetings
- Reports
- Search
- Events

---

## Authentication

Authentication required.

Designed for future multi-user support.

---

## Authorization

Role-based access.

Managed at gateway layer.

---

## Request Tracing

Every request includes:

- Request ID
- Trace ID

Used for:

- Langfuse
- Debugging
- Audit trails

---

## Event-First Mutations

Mutations generate events.

Examples:

- Create Thesis
- Create Meeting
- Place Order
- Close Position

Event publication is mandatory.

---

## Cost Visibility

Frontend receives live:

- Meeting Cost
- Agent Cost
- Tool Cost

Cost tracking is first-class.

---

## Error Contract

All APIs return structured errors.

Fields:

- Error Code
- Message
- Trace ID

---

## Auditability

API actions must be traceable to:

- User
- Agent
- Meeting
- Thesis
- Portfolio

---

## Architectural Principles

1. API Gateway is the only entry point.
2. REST for commands.
3. WebSocket for live updates.
4. Events are strongly typed.
5. Contracts are versioned.
6. Every mutation emits events.
7. Cost visibility is mandatory.
8. Request tracing is universal.

End of Document
