---
type: trading-strategy
title: High-Volatility Trend-Following Breakout
description: Capitalizes on structural price expansions outside of established ranges during high-volatility, high-volume market regimes.
regime_match:
  volatility: HIGH
  trend: STRONG
  volume: HIGH
target_assets: [SPY, QQQ, IWM, XLK, GDX, USO]
max_holding_period: intra-day
tags: [trend-following, breakout, momentum, high-vol]
timestamp: 2026-07-15
---

# High-Volatility Trend-Following Playbook

This strategy assumes that during periods of high structural volatility, price breakouts through local key boundaries represent sustained institutional momentum rather than temporary overextensions. 

## 1. Technical Indicators
* **Donchian Channels (20-period):** Tracks the highest high and lowest low of the past 20 candles.
* **Average True Range (ATR, 14-period):** Used to scale dynamic trailing stops based on asset volatility.
* **Volume Moving Average (20-period):** Ensures structural breakouts are backed by institutional liquidity.

## 2. Entry Rules

The background engine must monitor the ticker loop continuously when this strategy is selected by the AI router.

### Long Entry (BUY)
* Current market regime matches `volatility: HIGH` and `trend: STRONG` (e.g., VIX > 20 or market wide ATR expansion).
* The 1-minute or 5-minute candlestick closes completely **above** the upper 20-period Donchian Channel line.
* **Volume Filter:** The volume on the breakout candle must be at least **1.5x** the 20-period Volume Moving Average.

### Short Entry (SELL)
* The 1-minute or 5-minute candlestick closes completely **below** the lower 20-period Donchian Channel line.
* **Volume Filter:** Volume must be at least **1.5x** the 20-period Volume Moving Average.

## 3. Exit & Risk Rules

Because high volatility increases the threat of whipsaws (false breakouts), the stop-loss must be dynamic.

* **Initial Stop-Loss:** Calculated instantly at entry using $3 \times \text{ATR}$.
* **Trailing Stop-Loss:** As the trade moves in our favor, the engine adjusts the stop-loss up (for longs) or down (for shorts) continuously. The stop is fixed at $2.5 \times \text{ATR}$ away from the lifetime high of the current trade.
* **Take Profit:** This strategy does not use hard profit targets. It runs a pure "let profits run" protocol. The trade is exited *only* when the price pulls back and hits the trailing ATR stop line.
* **Hard Cutoff:** Like all intraday strategies in this system, the executor must close all active trades at **3:55 PM EST** to remove overnight capital exposure.

## 4. Specific Risk Adjustments for the AI Engine

High-volatility assets experience larger moves. The AI engine must adjust position sizes downward to keep per-trade risk identical to the mean-reversion model.

$$Position\ Size\ (Shares) = \frac{\text{Capital} \times \text{Risk}\%}{3 \times \text{ATR}}$$