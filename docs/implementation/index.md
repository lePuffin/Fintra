# OKF Trading Bot Bundle Index

This bundle defines the architecture, strategies, and operational states for a continuous stock, ETF, and ETC trading application with a real-time Streamlit dashboard.

## Core System Architecture
* [State Machine & Database](/system/state_machine.md) - Details on RUNNING, PAUSED, and STOPPING states.
* [Portuguese Tax Module](/system/tax_module.md) - Rules for calculating post-tax performance metrics.
* [AI Telemetry & Cost Tracker](/system/ai_telemetry.md) - Tracks active LLM metrics, token consumption, and running API costs.

## Trading Strategy Playbooks
* [Mean Reversion Playbook](/strategies/mean_reversion.md) - Low-volatility ranging market strategy.
* [Trend Following Playbook](/strategies/trend_following.md) - High-volatility breakout strategy.