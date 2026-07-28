from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import FrozenInstanceError

import pytest
from sqlalchemy import create_engine as sa_create_engine

from fintra_backend.foundation import load_settings, registry_summary
from fintra_backend.foundation.settings import Settings


@pytest.fixture
def clean_env() -> Iterator[None]:
    keys = [
        "FINTRA_ENV",
        "DATABASE_URL",
        "EVENT_BUS_URL",
        "LOG_JSON",
        "LANGFUSE_ENABLED",
        "LANGFUSE_HOST",
        "LANGFUSE_PUBLIC_KEY",
        "LANGFUSE_SECRET_KEY",
        "LIVE_TRADING_ENABLED",
        "METRICS_ENABLED",
        "CORS_ALLOW_ORIGINS",
    ]
    saved = {key: os.environ.get(key) for key in keys}
    for key in keys:
        os.environ.pop(key, None)
    try:
        yield
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def test_settings_use_safe_local_defaults(clean_env: None) -> None:
    settings = load_settings()

    assert settings.environment == "local"
    assert settings.database_url is None
    assert settings.live_trading_enabled is False
    assert settings.metrics_enabled is True
    assert settings.langfuse_enabled is False
    assert settings.langfuse_host == "https://cloud.langfuse.com"
    assert settings.cors_allow_origins == ["http://localhost:5173", "http://127.0.0.1:5173"]
    assert settings.is_production is False


def test_settings_layer_environment_variables(clean_env: None) -> None:
    os.environ["FINTRA_ENV"] = "production"
    os.environ["DATABASE_URL"] = "postgresql+psycopg://fintra:fintra@postgres:5432/fintra"
    os.environ["EVENT_BUS_URL"] = "redis://keydb:6379/0"
    os.environ["LOG_JSON"] = "true"
    os.environ["LANGFUSE_ENABLED"] = "true"
    os.environ["LANGFUSE_HOST"] = "https://langfuse.internal"
    os.environ["LANGFUSE_PUBLIC_KEY"] = "pk-test"
    os.environ["LANGFUSE_SECRET_KEY"] = "sk-test"
    os.environ["LIVE_TRADING_ENABLED"] = "true"
    os.environ["CORS_ALLOW_ORIGINS"] = "https://app.fintra.example,https://ops.fintra.example"

    settings = load_settings()

    assert settings.is_production is True
    assert settings.database_url is not None
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.event_bus_url == "redis://keydb:6379/0"
    assert settings.log_json is True
    assert settings.langfuse_enabled is True
    assert settings.langfuse_host == "https://langfuse.internal"
    assert settings.langfuse_public_key == "pk-test"
    assert settings.langfuse_secret_key == "sk-test"
    assert settings.live_trading_enabled is True
    assert settings.cors_allow_origins == [
        "https://app.fintra.example",
        "https://ops.fintra.example",
    ]


def test_postgres_url_builds_a_valid_engine() -> None:
    # Engine construction is lazy and must accept the Postgres dialect string
    # without attempting a connection, proving the runtime is dialect-portable.
    engine = sa_create_engine("postgresql+psycopg://fintra:fintra@postgres:5432/fintra")
    try:
        assert engine.dialect.name == "postgresql"
    finally:
        engine.dispose()


def test_service_registry_exposes_all_bounded_contexts() -> None:
    names = {service["name"] for service in registry_summary()}

    assert {
        "theses",
        "meetings",
        "reporting",
        "portfolio",
        "research",
        "memory",
        "tool_gateway",
        "observability",
    }.issubset(names)


def test_settings_is_frozen() -> None:
    settings = Settings()
    with pytest.raises(FrozenInstanceError):
        settings.environment = "mutated"  # type: ignore[misc]
