---
type: financial-calculator
title: Portuguese Capital Gains Tax Module
description: Computes the mandatory 28% flat tax deduction on all positive closed-loop stock trades.
resource: local://system/tax_module
tags: [tax, metrics, compliance]
timestamp: 2026-07-15
---

# Portuguese Tax Math Specifications

Under Portuguese tax resident rules, gains from equities, ETFs, and ETCs are taxed at a flat rate of 28% (under standard Portuguese Capital Gains Tax regimes). This module isolates profits and runs the calculation.

## Mathematical Equations

Let $P_{\text{gross}}$ be the gross session profit and $P_{\text{net}}$ be the real take-home profit.

### Gross Profit Formulation
For all closed trades in the current session:

$$P_{\text{gross}} = \sum_{i=1}^{n} \left( (\text{Exit Price}_i - \text{Entry Price}_i) \times \text{Shares}_i \right) - \text{Broker Fees}$$

### Net Profit Formulation
We apply the Portuguese 28% tax rate only if the session net profit is positive. If the session net profit is flat or negative, no tax reduction is displayed:

$$P_{\text{net}} = \begin{cases} 
P_{\text{gross}} \times (1 - 0.28), & \text{if } P_{\text{gross}} > 0 \\
P_{\text{gross}}, & \text{if } P_{\text{gross}} \leq 0 
\end{cases}$$

## UI Display Rule
The Streamlit dashboard must display both the **Gross Profit** and the **Net Profit (Post-Tax)** metrics clearly to provide real-time tax visibility.