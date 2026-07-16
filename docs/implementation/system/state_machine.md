---
type: system-module
title: State Machine and Database Architecture
description: Defines the state-dependent loops for continuous runtime, multi-threading, and broker execution.
resource: local://system/state_machine
tags: [architecture, sqlite, states]
timestamp: 2026-07-15
---

# State Machine & Database Specification

To enable continuous trading without blocking the user interface, the UI and the trading engine communicate via a shared SQLite database.

## 1. Database Schema
The database must contain the following tables:

### `system_state`
Tracks the active user toggle and strategy selection.
* `id` (INTEGER PRIMARY KEY)
* `current_state` (TEXT) -> Values: `'RUNNING'`, `'PAUSED'`, `'STOPPING'`, `'OFF'`
* `active_strategy` (TEXT) -> The filename of the chosen strategy (e.g., `'mean_reversion'`)

### `portfolio_metrics`
Saves time-series data of account valuation.
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)
* `equity` (REAL) -> Real-time total liquid value
* `gross_profit` (REAL) -> Cumulative session gross profit
* `net_profit` (REAL) -> Post-tax profit

### `trades`
Logs all entry and exit events.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `symbol` (TEXT)
* `direction` (TEXT) -> `'BUY'` or `'SELL'`
* `price` (REAL)
* `shares` (INTEGER)
* `status` (TEXT) -> `'OPEN'` or `'CLOSED'`
* `timestamp` (DATETIME)

## 2. State Actions

### 🟢 RUNNING State
* Background thread runs technical indicator calculations.
* Continuously scans watchlists; executes buy/sell signals through the Alpaca API.

### 🟡 PAUSED State
* Keeps all open trades and broker-side bracket orders alive (stops/targets remain active on the server).
* Blocks the background engine from opening *new* positions.

### 🔴 STOPPING (Orderly Liquidation) State
* Triggers when the user clicks 'Stop'.
* Calculates an incremental wind-down window of 15 minutes.
* Divides total position size by 5 and executes 5 small sell-limit orders over the period (Time-Weighted Average Price execution) to mitigate market impact.
* Updates state to `'OFF'` once all positions are closed.