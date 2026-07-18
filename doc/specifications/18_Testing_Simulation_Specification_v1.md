# Digital Investment Firm
# Testing & Simulation Specification v1.0

Status: Approved

## Philosophy
Capital protection is the primary testing objective.

A strategy, agent, workflow, model, or prompt must prove itself before it can influence real capital.

## Testing Pyramid

Unit Tests
→ Integration Tests
→ Workflow Tests
→ Agent Simulations
→ Paper Trading
→ Live Trading

Every level must pass before promotion.

## Unit Testing
Required for:
- Domain models
- Services
- Tools
- Portfolio calculations
- Risk calculations
- Utility libraries

## Integration Testing
Required integrations:
- PostgreSQL
- KeyDB
- Temporal
- Langfuse
- Tool Gateway
- Broker Adapters

## End-to-End Testing
Validate:
Research → Meeting → Thesis → Decision → Execution → Monitoring

## Historical Backtesting
Supports:
- Portfolio simulations
- Full agent meetings
- Thesis generation
- Trade generation

## Historical Meeting Simulation
Agents only receive information available at that point in time.

## Lookahead Bias Protection
Mandatory.

## Paper Trading
Mandatory before live trading.

## Promotion Pipeline
Simulation → Paper Trading → Live Trading

## Live Trading Eligibility
Requires:
- Minimum simulation history
- Minimum paper trading history
- Risk threshold compliance
- Governance approval

## Agent Evaluation
Track:
- Accuracy
- Profitability
- Risk awareness
- Cost efficiency

## Model Comparison Framework
Supports provider and model comparisons.

## Prompt Comparison Framework
Supports A/B testing and prompt version evaluation.

## Tool Evaluation
Supports benchmarking research and data providers.

## Cost Regression Testing
Detect:
- Increased costs
- Reduced efficiency
- Cost anomalies

## Performance Regression Testing
Track:
- Latency
- Failures
- Workflow duration
- Resource usage

## Synthetic Market Scenarios
- Bull markets
- Bear markets
- Sideways markets
- High volatility periods

## Crisis Testing
- 2008 crisis
- 2020 pandemic crash
- Flash crashes
- Custom crises

## Broker Simulation
Supports:
- Rejections
- Partial fills
- Delays
- Disconnects

## Chaos Testing
Supports outages and failures across critical services.

## Temporal Workflow Testing
Validate:
- Retries
- Recovery
- Resumption
- Failure handling

## Memory Testing
Evaluate:
- Retrieval quality
- Consolidation quality
- Linking quality
- Search quality

## Research Testing
Evaluate:
- Fact extraction
- Discovery quality
- Lead generation
- Thesis generation

## Reputation Testing
Validate:
- Reputation updates
- Influence updates
- Replacement triggers

## Portfolio Metrics
Track:
- Return
- Volatility
- Max Drawdown
- Sharpe Ratio
- Sortino Ratio

## Live Trading Certification
Required before live trading.

## Certification Report
Contains:
- Simulation results
- Paper trading results
- Risk metrics
- Cost metrics
- Agent metrics
- Governance approval status

## Promotion Blocking Conditions
Blocked by:
- Failed tests
- Risk violations
- Missing paper-trading history
- Governance rejection

## Continuous Validation
Promotion is not permanent.

## Environment Parity
Testing should mirror production whenever practical.

## Model Execution Modes
Supports:
- Mock models
- Real models

## Specification Traceability
Requirements should map to acceptance tests.

## Test Artifacts
Persist:
- Test runs
- Results
- Metrics
- Reports
- Failures

## Governance Integration
Testing influences:
- Agent reputation
- Agent replacement
- Promotion decisions
- Live trading eligibility

## Principles
1. Capital protection first.
2. Historical realism matters.
3. No lookahead bias.
4. Paper trading is mandatory.
5. Promotion requires evidence.
6. Cost efficiency matters.
7. Chaos testing is required.
8. Validation never stops.
9. Requirements must be testable.
10. Live trading must be earned.

End of Document
