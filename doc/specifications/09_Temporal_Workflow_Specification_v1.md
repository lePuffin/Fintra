
# Digital Investment Firm

# Temporal Workflow Specification v1.0

Status: Approved

## Workflow Categories

Business Workflows:

- Discovery
- Screening
- Meetings
- Thesis Lifecycle
- Execution
- Monitoring

Platform Workflows:

- Embeddings
- Memory Consolidation
- Agent Evaluation
- Agent Replacement
- Report Generation

## Thesis Lifecycle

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

## Discovery

Triggers:

- User
- Watchlists
- Autonomous discovery

Output:
Candidate thesis.

## Screening

Outputs:

- PASS
- FAIL

PASS:

- Create thesis
- Schedule meeting

FAIL:

- Archive candidate

## Meetings

Contains:

- One LangGraph execution

Lifecycle:

- Context assembly
- Discussion
- Voting
- Decision
- Report generation

Completion:
Report generated.

Research and decision progression is represented through thesis status transitions and final decision types, not through separate meeting outcome enums.

## Decision Types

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

## Execution

Responsibilities:

- Governance validation
- Risk validation
- Order submission
- Execution confirmation

## Monitoring

Triggers:

- Scheduled checks
- News events
- Filing events
- Risk events

Actions:

- Reduce Position
- Close Position
- Open Emergency Meeting
- No Action

Cannot open positions.

## Research Refresh

Time-based and event-driven.

## News Ingestion

Parallel fan-out processing.

## Fact Extraction

Immediate.

Outputs:

- Facts
- Entities
- Metadata
- Thesis links

## Embeddings

Queued through Temporal.

## Reports

Asynchronous generation.

Outputs:

- Markdown
- Structured JSON

## Agent Evaluation

Runs:

- Per meeting
- Daily
- Weekly

## Agent Replacement

Flow:
Evaluate
→ Chairman Review
→ Approval
→ Replacement
→ Memory Transfer
→ Onboarding

## Memory Consolidation

Nightly.

Produces:

- Lessons
- Warnings
- Success patterns

## Cost Tracking

Real-time.

Tracks:

- Agent cost
- Meeting cost
- Tool cost
- Model cost
- Portfolio cost

## Human Intervention

Creates sub-workflows.

## Simulation

Supports:

- Historical replay
- Paper trading

Replays:

- Signals
- Trades
- Portfolio state

Does not replay meetings.

## Recovery

Resume exact state.

## Multi-Portfolio

Independent workflow trees.

## Retention

Configurable.

## Autonomous Priorities

1. Managing open positions
2. Finding opportunities
3. Improving agents
4. Reporting

End of Document
