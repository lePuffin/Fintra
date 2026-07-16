# Fintra

Layered trading platform scaffold for an operator-facing stock, ETF, and ETC trader with a dark dashboard UI.

## Current Implementation Slice

This repository now includes the first runnable implementation slice with separated code layers:

- `apps/backend` - Python trading and AI service with separated API, application, domain, and infrastructure layers
- `apps/frontend` - React/Vite dark-theme dashboard
- `packages/contracts` - shared DTOs and domain-facing types
- `packages/domain` - TypeScript-side domain helpers retained for frontend-aligned contracts during transition
- `packages/interfaces` - TypeScript-side abstractions retained for frontend-aligned contracts during transition
- `packages/application` - TypeScript-side application helpers retained for frontend-aligned contracts during transition
- `packages/database` - TypeScript-side persistence helpers retained for frontend-aligned contracts during transition
- `packages/board-support` - runtime configuration helpers for the web stack

The Python backend now persists state in SQLite, including the documented `system_state`, `portfolio_metrics`, `trades`, and `ai_telemetry_log` tables.

## Scripts

- `npm run setup:api`
- `npm install`
- `npm run dev:api`
- `npm run dev:web`
- `npm run dev:all` (or `npm run dev`)
- `npm run stop` (force-stop Fintra dev services and free ports 4000/5173)
- `npm run build`
- `npm run check`

## AI Provider Configuration (OpenAI SDK)

The backend uses one OpenAI SDK integration path and supports exactly three providers:

- `github` (GitHub Models)
- `openai` (OpenAI direct)
- `deepseek` (DeepSeek via OpenAI-compatible endpoint)

Create your secrets from [apps/backend/.env](apps/backend/.env) and export them before running the API.

When using `npm run dev:api` or `npm run dev:all`, the backend now auto-loads `apps/backend/.env` if it exists.

Required variables:

- `AI_PROVIDER`
- `AI_API_KEY`
- `AI_MODEL`

Optional variables:

- `AI_BASE_URL`
- `AI_OWNER_LABEL`
- `AI_TIMEOUT_SECONDS`
- `AI_MAX_TOKENS`
- `AI_TEMPERATURE`
- `AI_MIN_CONFIDENCE`
- `AI_INFERENCE_INTERVAL_SECONDS`
- `RISK_MAX_POSITION_SHARES_PER_SYMBOL`
- `RISK_INTENT_COOLDOWN_SECONDS`
- `RISK_ENFORCE_MARKET_HOURS`
- `RISK_MARKET_TIMEZONE`
- `RISK_MARKET_OPEN_TIME`
- `RISK_MARKET_CLOSE_TIME`

Researcher role variables (live news + FinBERT sentiment):

- `RESEARCH_NEWS_ENABLED` (default `true`)
- `RESEARCH_NEWS_API_KEY` (NewsAPI key; if missing, news falls back to market-context proxy)
- `RESEARCH_NEWS_BASE_URL` (default `https://newsapi.org/v2/everything`)
- `RESEARCH_NEWS_PAGE_SIZE` (default `5`)
- `RESEARCH_FINBERT_ENABLED` (default `true`)
- `RESEARCH_FINBERT_API_TOKEN` (Hugging Face Inference token; optional but recommended)
- `RESEARCH_FINBERT_MODEL_URL` (default `https://api-inference.huggingface.co/models/ProsusAI/finbert`)
- `RESEARCH_TIMEOUT_SECONDS` (default `10.0`)

Example profiles:

1. GitHub Models
	`AI_PROVIDER=github`
	`AI_BASE_URL=https://models.inference.ai.azure.com`
	`AI_MODEL=openai/gpt-4o-mini`

2. OpenAI Direct
	`AI_PROVIDER=openai`
	`AI_BASE_URL=https://api.openai.com/v1`
	`AI_MODEL=gpt-4o-mini`

3. DeepSeek
	`AI_PROVIDER=deepseek`
	`AI_BASE_URL=https://api.deepseek.com/v1`
	`AI_MODEL=deepseek-chat`

If AI settings are not provided, the system falls back to the deterministic internal strategy router.
