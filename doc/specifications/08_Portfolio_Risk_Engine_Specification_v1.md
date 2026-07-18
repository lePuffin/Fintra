
# Digital Investment Firm
# Portfolio & Risk Engine Specification v1.0

Status: Approved

## Philosophy

Capital allocation is governed by:
- Thesis quality
- Confidence
- Risk
- Portfolio constraints
- Governance rules

Governance always overrides portfolio decisions.

## Portfolio Objectives

Configurable per portfolio:
- Absolute Return
- Risk Adjusted Return
- Capital Preservation

## Position Sizing

Hybrid model.

Inputs:
- Confidence
- Risk score
- Portfolio constraints
- Exposure
- Available capital

Final sizing determined by Portfolio Manager.

## Position Limits

Configurable:
- Maximum position size
- Minimum position size

## Cash Management

Supported:
- Fully invested
- Minimum reserve
- Dynamic reserve

## Exposure Controls

Track:
- Position exposure
- Sector exposure
- Country exposure
- Currency exposure
- Theme exposure

## Long / Short

Supported.

Long and short exposure tracked independently.

## ETF Handling

ETFs contribute to exposure calculations.

Future support:
- Look-through analysis

## Risk Scoring

Range:
0-100

Sources:
- Business risk
- Financial risk
- Market risk
- Concentration risk
- Thesis risk

## Confidence Usage

Confidence affects:
- Position size
- Monitoring frequency
- Review frequency

## Stop Loss Framework

Supported:
- Hard stop loss
- Soft stop loss

## Profit Taking

Supported:
- Fixed targets
- Dynamic targets

## Monitoring Authority

Monitoring may:
- Reduce positions
- Close positions

Monitoring may not:
- Open positions
- Increase positions

## Drawdown Controls

Configurable thresholds:
- Warning
- Restriction
- Emergency

## Benchmarks

Supported:
- S&P 500
- NASDAQ 100
- MSCI World
- Custom

## Rebalancing

Hybrid:
- Scheduled
- Event-driven

## Currency Management

Base currency:
EUR

Track:
- Currency exposure
- FX impact
- FX-adjusted returns

Store only FX rates actually used.

## Position Lifecycle

States:
- OPEN
- MONITORING
- REDUCING
- EXITING
- CLOSED

## Emergency Controls

Governance may:
- Block new positions
- Force reductions
- Force liquidation

## Performance Attribution

Track by:
- Portfolio
- Thesis
- Security
- Agent

## Portfolio Metrics

Track:
- Total Return
- Annualized Return
- Volatility
- Sharpe Ratio
- Sortino Ratio
- Max Drawdown
- Win Rate
- Profit Factor

## Security Metrics

Track:
- Return
- Volatility
- Contribution
- Thesis performance

## Thesis Metrics

Track:
- Return
- Duration
- Confidence history
- Outcome quality

## Agent Metrics

Track:
- Contribution
- Accuracy
- Risk-adjusted contribution
- Cost efficiency

## Governance Validation

Validate:
- Position limits
- Exposure limits
- Drawdown limits
- Cash requirements
- Risk constraints

Violations block execution.

## Portfolio Independence

Each portfolio maintains:
- Objectives
- Limits
- Benchmarks
- Exposures

## Audit Requirements

Store:
- Allocation decisions
- Sizing calculations
- Risk calculations
- Governance decisions
- Benchmark comparisons

End of Document
