# Digital Investment Firm

# Frontend UX & Meeting Room Specification v1.0

Status: Approved

## Core Principles

- Investment Committee Room experience
- Discussion-first UX
- Portfolio awareness
- Live agent activity
- Continuous voting visibility
- Accountability and attribution
- Desktop-first
- Dark theme by default with light theme support

## Information Priority

1. Agent discussion
2. Portfolio impact
3. Tool activity
4. Voting and confidence
5. Research evidence
6. Reports

## Landing Page

Command Center

Modules:

- Active Meetings
- Portfolio Summary
- Alerts
- Watchlists
- Recent Reports
- Monitoring Events

## Meeting Room

Layout:

- Security Header
- Consensus Banner
- Discussion Area
- Activity Stream
- Portfolio Sidebar
- Collapsible Agent Panel

## Security Header

Displays:

- Security
- Ticker
- Price
- Position Size
- PnL
- Thesis Status

Thesis status labels use the canonical ThesisStatus enum:

- DISCOVERED
- RESEARCHING
- UNDER_REVIEW
- APPROVED
- REJECTED
- HOLD
- ACTIVE
- CLOSED
- ARCHIVED

Includes small supporting chart.

## Consensus Banner

Always visible.

Displays:

- Current Consensus
- Current Confidence
- Portfolio Manager Decision
- Meeting Cost
- Remaining Budget

Decision labels use the canonical DecisionType enum:

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

## Agent Cards

Visible in collapsible panel.

Displays:

- Role
- Model
- Current Vote
- Confidence
- Status
- Reputation
- Win Rate
- Total PnL Influenced
- Session Cost

## Agent Status

Detailed statuses:

- Speaking
- Reading Filing
- Running Analysis
- Evaluating Risk
- Monitoring News
- Waiting

## Discussion Area

Primary focus.

Features:

- Chronological timeline
- Token streaming
- Human interventions
- Linked evidence

## Activity Stream

Dedicated panel.

Shows:

- Tool calls
- MCP activity
- Research retrieval
- Calculations
- Broker actions
- Memory updates

## Voting

Continuous tracking.

Per agent:

- Current vote
- Vote history
- Confidence history

## Costs

Live visibility.

Displays:

- Meeting cost
- Agent cost
- Token usage
- Tool usage

## Portfolio Sidebar

Always visible summary:

- Cash
- Exposure
- Open Positions
- Portfolio Value

Expandable details:

- Allocation
- Risk metrics
- Historical returns

## Research Workspace

Displays:

- News
- Filings
- Facts
- Related theses
- Watchlists

## Alerts Center

Displays:

- Risk alerts
- Monitoring actions
- Major news
- Agent replacement events
- Meeting events

## Accountability

Track contribution of:

- Research Lead
- Evaluation Lead
- Risk Officer
- Portfolio Manager

Outcomes affect:

- Reputation
- Performance metrics
- Reviews

## Human Controls

Chairman Control Panel:

- Ask Question
- Request Analysis
- Inject Context
- Pause Meeting
- Resume Meeting

## Meetings

Multiple simultaneous meetings supported through tabs.

## Reports

Rich report viewer.

Supports:

- Executive Summary
- Sources
- Votes
- Confidence
- Financial metrics
- Execution results

## Portfolio View

Thesis-first view.

Displays:

- PnL
- Current thesis
- Decision history
- Confidence evolution
- Contributing agents

## Backtesting

Traditional backtesting interface.

Displays:

- Returns
- Drawdown
- Risk metrics
- Trade history

## Notifications

Full event center.

Examples:

- Meeting Started
- Meeting Finished
- Position Opened
- Position Closed
- Short Position Opened
- Short Position Covered
- Thesis Moved To ACTIVE
- Thesis Moved To CLOSED
- Alert Triggered
- Agent Replaced

## Technology

Frontend:

- React
- TypeScript
- Zustand

Communication:

- REST
- WebSocket

End of Document
