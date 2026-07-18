# Digital Investment Firm
# Tool Gateway & MCP Specification v1.0

Status: Approved

## Philosophy

Agents operate through tools.

Agents do not directly access external systems.

All access flows through the Tool Gateway.

Benefits:
- Auditing
- Cost tracking
- Governance enforcement
- Permission control
- Observability

## Architecture

Agent
→ Tool Gateway
→ Tool Adapter
→ External System

Examples:
- MCP Servers
- Broker APIs
- News APIs
- SEC/EDGAR
- Quant Service

## Tool Risk Levels

Level 0
- Read only

Level 1
- Research

Level 2
- Analysis

Level 3
- Portfolio modification

Level 4
- Trading

Governance controls access.

## Tool Permissions

Role-based permissions.

Configured via:
- OKF files
- Database policies

Hybrid governance model.

## Trading Authority

Only Portfolio Manager may execute trades.

Other roles may:
- Recommend
- Analyze
- Vote

They may not trade.

## Code Execution Policy

No generic code execution tool is available.

If agents identify missing analytical capabilities:

- They must report the limitation
- They must request a new capability

Human maintainers implement approved tools.

Agents never execute arbitrary code.

## Browser Automation

Provided through browser tooling and MCP servers.

Allowed roles:
- Research Lead
- Evaluation Lead

Use cases:
- Investor relations pages
- Filings
- Earnings materials
- Public websites

## Quantitative Models

Exposed through dedicated Quant Service.

Examples:
- DCF
- Comparable Companies
- Portfolio VaR
- Position Sizing
- Sharpe Ratio
- Drawdown Analysis

## Source Types

Supported:
- News APIs
- SEC/EDGAR
- Company IR pages
- Earnings transcripts
- Analyst reports
- Social media

## Trust Scoring

Sources have configurable trust scores.

Example:
- SEC Filing = 100
- Company IR = 95
- Reuters = 90
- Social Media = configurable

Trust scores affect confidence calculations.

## MCP Registration

Supported methods:
- Configuration
- Database

Hybrid registration model.

## Tool Persistence

Every tool call stores:
- Input
- Output
- Cost
- Latency
- Agent
- Meeting
- Thesis
- Portfolio
- Timestamp

## Cost Attribution

Costs attributed to:
- Agent
- Meeting
- Thesis
- Portfolio

Tracked in real time.

## Caching

Supported:
- News
- Filings
- Web pages
- Quantitative calculations

Cache policies configurable.

## Failure Handling

Strategy:
Retry
→ Fallback
→ Failure

All failures logged.

## Tool Chaining

Supported.

Example:

Research
→ News Search
→ Filing Retrieval
→ Quant Service
→ Memory Update

## Broker Integration

Access path:

Portfolio Manager
→ Tool Gateway
→ Execution Service
→ Broker

Direct broker access prohibited.

## Execution Controls

Before trade submission:

- Governance validation
- Portfolio validation
- Risk validation

All must pass.

## Auditing

All tool activity is auditable.

Store:
- Request
- Response
- Errors
- Cost
- Latency
- Version information

## Observability

Metrics:
- Tool usage
- Success rate
- Failure rate
- Cost
- Latency
- Cache hit rate

## Security

Tools execute with least privilege.

Agents only receive permissions required by their role.

## Future Expansion

New tools may be added without code changes to agents.

Requirements:
- Registration
- Governance approval
- Permission assignment
- Observability integration

End of Document
