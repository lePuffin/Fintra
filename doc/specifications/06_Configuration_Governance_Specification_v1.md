# Digital Investment Firm

# Configuration & Governance Specification v1.0

Status: Approved

## Governance Philosophy

Code = Capabilities
Configuration = Behavior
Governance = Constraints

Governance always overrides agent decisions.

## Configuration Hierarchy

Priority (highest to lowest):

Role Override
→ Environment Override
→ Global Configuration

## Configuration Organization

Configuration stored as multiple OKF files.

Structure:

config/
├── models/
├── roles/
├── prompts/
├── portfolio/
├── risk/
├── monitoring/
├── discovery/
├── governance/
├── runtime/
└── environments/

## Environments

Supported:

- dev
- test
- paper
- live

## Model Governance

Models may change only between meetings.

Per-role configuration:

- Primary model
- Fallback model
- Provider settings
- Context settings

## Personality Governance

Agents may propose personality changes.

Changes are evaluated after performance review cycles.

Personality updates never occur during active meetings.

## Tool Governance

Hybrid model.

Static permissions:

- OKF configuration

Dynamic permissions:

- Database policies

## MCP Governance

Hybrid model.

Controlled by:

- Role permissions
- Environment permissions
- Runtime policies

## Risk Governance

Hybrid model.

Static defaults:

- Configuration files

Dynamic rules:

- Database policies

Examples:

- Max position size
- Sector exposure
- Country exposure
- Daily risk limits
- Capital allocation rules

## Position Sizing Governance

Portfolio Manager determines sizing.

Portfolio Manager may not exceed configured limits.

Governance wins.

## Discovery Governance

Autonomous discovery allowed.

Discovery limits configurable:

Examples:

- max_new_ideas_per_day
- max_active_theses
- max_screening_budget

## Monitoring Governance

Monitoring may:

- Reduce positions
- Close positions

Monitoring may not:

- Open positions
- Increase positions

Monitoring actions are limited to governance-defined critical conditions.

Monitoring actions require configured confidence thresholds.

## Agent Evaluation

Evaluation frequencies:

- Per meeting
- Daily
- Weekly

Combined evaluation model.

## Agent Replacement

Replacement authority:

Chairman Agent

Inputs:

- Reputation
- Performance
- Compliance
- Behavioral metrics

Replacement flow:

Review
→ Recommendation
→ Approval
→ Replacement

## Reputation System

Reputation is configurable.

Inputs may include:

- Returns
- Risk-adjusted returns
- Accuracy
- Cost efficiency
- Thesis quality
- Research quality

## Performance Priority

Ordered importance:

1. Portfolio Returns
2. Risk-adjusted Returns
3. Accuracy
4. Thesis Quality
5. Research Quality
6. Cost Efficiency

## Meeting Governance

Portfolio Manager is the only role that may close a meeting.

Timeout and human intervention may trigger escalation, but final closure remains a Portfolio Manager decision.

## Budget Governance

Budgets:

- Tokens
- Cost
- Tool Calls
- Interruptions

When exhausted:

Portfolio Manager decides:

- BUY
- SELL
- SHORT
- COVER
- HOLD
- DROP

## Memory Governance

Retention:

1 month

After expiration:

Archive

Not delete.

## Version Governance

Every decision stores:

- Configuration version
- Prompt version
- Model version
- Runtime version

## Authority Hierarchy

Human Operator
→ Governance Policies
→ Chairman Agent
→ Portfolio Manager
→ Committee Agents

Governance overrides all agents.

## Governance as CRO

No separate CRO agent.

Governance policies act as the firm's Chief Risk Officer.

Example:

Portfolio Manager:
BUY

Governance:
Position limit exceeded

Result:

Trade blocked.

## Configuration Domains

Models:

- Providers
- Fallbacks
- Context windows

Roles:

- Personalities
- Biases
- Permissions

Portfolio:

- Limits
- Allocations
- Currency settings

Risk:

- Exposure
- Concentration
- Drawdown

Monitoring:

- Thresholds
- Actions

Discovery:

- Screening
- Budgets

Runtime:

- Timeouts
- Budgets
- Interruptions

## Audit Requirements

All governance decisions are auditable.

Store:

- Rule evaluated
- Input values
- Outcome
- Timestamp
- Version references

End of Document
