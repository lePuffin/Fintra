---
type: trading-strategy
title: Mean Reversion Bollinger Band
description: Exploit short-term overextensions in highly liquid market indices and commodity ETFs.
regime_match:
  volatility: LOW
  trend: SIDEWAYS
  volume: AVERAGE
target_assets: [SPY, QQQ, DIA, GLD]
tags: [mean-reversion, low-vol]
timestamp: 2026-07-15
---

# Bollinger Mean Reversion Strategy

## Indicators
* Bollinger Bands (20-period, 2-SD)
* RSI (14-period)

## Execution Parameters
* **Entry (BUY):** Low volatility conditions. Price crosses below the lower Bollinger Band AND RSI < 30.
* **Stop Loss:** 1.5% below entry price.
* **Take Profit:** Price reaches the middle Moving Average line.