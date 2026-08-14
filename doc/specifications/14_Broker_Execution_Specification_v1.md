
# Digital Investment Firm
# Broker & Execution Specification v1.0

Status: Approved

## Philosophy

The execution layer is responsible for safely transforming investment decisions into broker actions.

Broker state is authoritative for external execution, fills, cash and corporate-action facts.

## Broker Architecture

Supports:
- Single broker
- Multi-broker

All brokers implement a common abstraction layer.

## Broker Interface

Core operations:

- place_order()
- cancel_order()
- get_positions()
- get_cash()
- get_orders()
- get_account()

Broker-specific APIs remain isolated.

## Trading Modes

Supported:

- Simulation
- Paper Trading
- Live Trading

Configured per portfolio.

## Portfolio Permissions

Each portfolio independently supports:

- Simulation
- Paper
- Live

## Order Types

Supported:

- Market
- Limit
- Stop
- Stop Limit

Future extensions allowed.

## Order Authority

Only Portfolio Manager may create orders.

Other agents may:
- Recommend
- Analyze
- Vote

They may not execute.

## Emergency Controls

Governance may:

- Close positions
- Liquidate portfolios

Emergency actions bypass meetings.

## Partial Fills

Partial fills are first-class entities.

Example:

Requested:
100 shares

Filled:
35 shares

Remaining:
65 shares

## Slippage Tracking

Store:

- Expected price
- Actual price
- Slippage

Used for evaluation and reporting.

## Position Synchronization

Broker state is authoritative for external execution state.

Internal state must reconcile with broker state.

## Reconciliation

Runs:

- On startup
- Daily

Additional reconciliation supported.

## Corporate Actions

Supported:

- Stock splits
- Reverse splits
- Dividends
- Spin-offs

Corporate actions are persisted.

## Settlement Tracking

Store:

- Trade date
- Settlement date

## FX Handling

Store:

- FX rates actually used
- Broker-reported conversions

Track FX impact on returns.

## Execution Validation

Required checks:

- Governance rules
- Risk limits
- Exposure limits
- Cash requirements

Any failure blocks execution.

## Failed Orders

Supported categories:

- Rejected
- Expired
- Cancelled
- Broker Error
- Network Error

Failures are persisted.

## Auditing

Every order stores:

- Agent
- Meeting
- Thesis
- Decision
- Portfolio
- Timestamp

Full traceability required.

## Live Trading Safeguards

Live trading requires:

- Portfolio live flag
- Explicit live enablement

Both must pass.

## Broker Events

Broker events become first-class events.

Examples:

- Order Filled
- Order Rejected
- Dividend
- Split
- Cash Movement

Published to event bus.

## Execution Timing

Supported:

- Immediate execution
- Scheduled execution

Configured per decision.

## Fractional Shares

Broker dependent.

Broker capabilities exposed through abstraction layer.

## Global Kill Switch

Supported.

Governance may:

STOP ALL TRADING

Overrides all execution requests.

## Execution Lifecycle

Decision
→ Validation
→ Order Creation
→ Submission
→ Broker Acknowledgement
→ Fill Events
→ Settlement
→ Monitoring

## Position Lifecycle Integration

Execution creates positions.

Monitoring manages positions.

Execution never performs autonomous portfolio management.

## Cost Tracking

Track:

- Commissions
- Fees
- FX costs
- Slippage

Used in portfolio evaluation.

## Reporting

Store:

- Orders
- Executions
- Fills
- Settlements
- Costs

Included in reports.

## Governance

Governance controls:

- Broker permissions
- Trading permissions
- Exposure permissions
- Emergency actions

## Principles

1. Broker state is authoritative for external execution state.
2. Portfolio Manager owns execution.
3. Governance overrides execution.
4. Every trade is auditable.
5. Live trading is explicitly enabled.
6. Risk checks occur before every order.
7. Execution is event-driven.

End of Document
