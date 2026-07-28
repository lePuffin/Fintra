from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from sqlalchemy import text

from fintra_backend.api import ApplicationState, create_application_state, create_router
from fintra_backend.db.config import get_database_url
from fintra_backend.db.session import create_engine
from fintra_backend.foundation import Settings, load_settings, registry_summary
from fintra_backend.foundation.telemetry import (
    MetricsRegistry,
    ObservabilityMiddleware,
    configure_logging,
)


def create_app(
    *,
    settings: Settings | None = None,
    state: ApplicationState | None = None,
) -> FastAPI:
    resolved_settings = settings or load_settings()
    database_url = resolved_settings.database_url or get_database_url()
    application_state = state or create_application_state(
        database_url,
        settings=resolved_settings,
    )

    configure_logging(resolved_settings)
    metrics = MetricsRegistry()

    app = FastAPI(
        title="Fintra Backend",
        version=resolved_settings.version,
    )
    app.state.settings = resolved_settings
    app.state.database_url = database_url
    app.state.metrics = metrics
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.cors_allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    if resolved_settings.metrics_enabled:
        app.add_middleware(ObservabilityMiddleware, metrics=metrics)
    app.include_router(create_router(application_state))

    @app.get("/health")
    def healthcheck() -> dict[str, str]:
        return {"status": "ok", "service": resolved_settings.service_name}

    @app.get("/ready")
    def readiness() -> dict[str, str]:
        engine = create_engine(database_url)
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        finally:
            engine.dispose()
        return {"status": "ready"}

    @app.get("/version")
    def version() -> dict[str, str]:
        return {
            "service": resolved_settings.service_name,
            "version": resolved_settings.version,
            "environment": resolved_settings.environment,
        }

    @app.get("/services")
    def services() -> dict[str, object]:
        return {"services": registry_summary()}

    @app.get("/metrics", response_class=PlainTextResponse)
    def prometheus_metrics() -> str:
        return metrics.render()

    return app


app = create_app()
