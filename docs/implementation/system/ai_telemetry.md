---
type: system-module
title: AI Model Telemetry and Cost Tracker
description: Monitors AI model selection, token usage, and accumulated operational API costs to compute absolute net session value.
resource: local://system/ai_telemetry
tags: [telemetry, pricing, database, tracking]
timestamp: 2026-07-15
---

# AI Telemetry and API Cost Tracking Specification

To ensure transparency regarding running costs, the engine must log every API request made to the LLM (Gemini, OpenAI, etc.). This data is stored in the database and deducted from the real-time session profits.

## 1. Database Schema

### `ai_telemetry_log`
Tracks every completion request and its respective payload weights.
* `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
* `model_name` (TEXT) — e.g., `'gemini-1.5-flash'`, `'gpt-4o'`
* `provider` (TEXT) — e.g., `'Google'`, `'OpenAI'`
* `prompt_tokens` (INTEGER)
* `completion_tokens` (INTEGER)
* `cost_usd` (REAL) — Calculated per transaction
* `timestamp` (DATETIME DEFAULT CURRENT_TIMESTAMP)

## 2. Token Pricing Parameters (Configurable)

The engine will calculate `cost_usd` based on the following standard per-million-token rates:

* **Google Gemini 1.5 Flash:**
  * Input: \$0.075 / 1,000,000 tokens
  * Output: \$0.30 / 1,000,000 tokens
* **OpenAI GPT-4o:**
  * Input: \$2.50 / 1,000,000 tokens
  * Output: \$10.00 / 1,000,000 tokens

### Cost Equation

Let $T_{\text{in}}$ be prompt tokens and $T_{\text{out}}$ be completion tokens. Let $R_{\text{in}}$ and $R_{\text{out}}$ be the corresponding rates per token.

$$Cost_{\text{usd}} = (T_{\text{in}} \times R_{\text{in}}) + (T_{\text{out}} \times R_{\text{out}}$$

Total cumulative session cost ($C_{\text{total}}$) is defined as:

$$C_{\text{total}} = \sum_{i=1}^{m} Cost_{\text{usd}, i}$$

---

## 3. Absolute Session Net Value Math

The real-time **Session Net Portfolio Value** ($V_{\text{net}}$) is the ultimate metric shown to the user. It factors in:
1. Initial Starting Capital ($V_{\text{initial}}$)
2. Post-tax session profit/loss ($P_{\text{net}}$) from the tax module
3. Accumulated AI API Costs ($C_{\text{total}}$)

$$V_{\text{net}} = V_{\text{initial}} + P_{\text{net}} - C_{\text{total}}$$

*Note: While tax calculations apply only to positive trading yields, AI API costs are absolute and are always deducted regardless of session performance.*