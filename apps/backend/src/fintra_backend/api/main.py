from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from fintra_backend.application.trading_app import TradingApplication
from fintra_backend.domain.models import DashboardSnapshot, StateChangeRequest, StrategyChangeRequest
from fintra_backend.infrastructure.ai_router import OpenAIStrategyRouter
from fintra_backend.infrastructure.market_data import YahooMarketDataFeedAdapter
from fintra_backend.infrastructure.memory_store import SQLiteTradingStore
from fintra_backend.infrastructure.research_provider import LiveNewsSentimentResearchProvider
from fintra_backend.settings import load_ai_settings, load_research_settings


logger = logging.getLogger(__name__)


store = SQLiteTradingStore()
ai_settings = load_ai_settings()
research_settings = load_research_settings()
ai_router = OpenAIStrategyRouter(ai_settings)
market_data_feed = YahooMarketDataFeedAdapter()
research_provider = LiveNewsSentimentResearchProvider(research_settings)
trading_app = TradingApplication(store, ai_router, market_data_feed, research_provider)
app = FastAPI(title='Fintra Trading Service', version='0.1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.on_event('startup')
def startup_inference_loop() -> None:
    trading_app.initialize_ready_state()

    try:
        trading_app.get_dashboard_snapshot()
    except Exception:  # pragma: no cover - best-effort warmup
        logger.exception('Dashboard warmup failed during startup')

    trading_app.start_background_inference(ai_settings.inference_interval_seconds)


@app.on_event('shutdown')
def shutdown_inference_loop() -> None:
    trading_app.stop_background_inference()


@app.get('/api/health')
def health() -> dict[str, str]:
    return {
        'status': 'ok',
        'service': 'fintra-python-backend',
    }


@app.get('/api/dashboard', response_model=DashboardSnapshot)
def get_dashboard() -> DashboardSnapshot:
    return trading_app.get_dashboard_snapshot()


@app.post('/api/system/state', response_model=DashboardSnapshot)
def change_system_state(request: StateChangeRequest) -> DashboardSnapshot:
    try:
        return trading_app.change_system_state(request.state)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post('/api/system/strategy', response_model=DashboardSnapshot)
def change_strategy(request: StrategyChangeRequest) -> DashboardSnapshot:
    try:
        return trading_app.change_active_strategy(request.strategy)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error