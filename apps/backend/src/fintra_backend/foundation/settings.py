from __future__ import annotations

import os
from dataclasses import dataclass, field


def _env(name: str, default: str) -> str:
    value = os.getenv(name)
    return value if value is not None and value != "" else default


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_csv(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return [part.strip() for part in raw.split(",") if part.strip()]


@dataclass(slots=True, frozen=True)
class Settings:
    """Environment-layered runtime settings.

    Values are sourced from environment variables with safe local defaults so the
    system runs out-of-the-box while remaining configurable per environment.
    """

    environment: str = field(default_factory=lambda: _env("FINTRA_ENV", "local"))
    service_name: str = field(default_factory=lambda: _env("FINTRA_SERVICE_NAME", "fintra-backend"))
    version: str = field(default_factory=lambda: _env("FINTRA_VERSION", "0.1.0"))
    database_url: str | None = field(default_factory=lambda: os.getenv("DATABASE_URL") or None)
    event_bus_url: str | None = field(default_factory=lambda: os.getenv("EVENT_BUS_URL") or None)
    log_level: str = field(default_factory=lambda: _env("LOG_LEVEL", "INFO"))
    log_json: bool = field(default_factory=lambda: _env_bool("LOG_JSON", False))
    langfuse_enabled: bool = field(default_factory=lambda: _env_bool("LANGFUSE_ENABLED", False))
    langfuse_host: str = field(
        default_factory=lambda: _env("LANGFUSE_HOST", "https://cloud.langfuse.com")
    )
    langfuse_public_key: str | None = field(
        default_factory=lambda: os.getenv("LANGFUSE_PUBLIC_KEY") or None
    )
    langfuse_secret_key: str | None = field(
        default_factory=lambda: os.getenv("LANGFUSE_SECRET_KEY") or None
    )
    live_trading_enabled: bool = field(
        default_factory=lambda: _env_bool("LIVE_TRADING_ENABLED", False)
    )
    metrics_enabled: bool = field(default_factory=lambda: _env_bool("METRICS_ENABLED", True))
    cors_allow_origins: list[str] = field(
        default_factory=lambda: _env_csv(
            "CORS_ALLOW_ORIGINS",
            ["http://localhost:5173", "http://127.0.0.1:5173"],
        )
    )
    auth_enabled: bool = field(default_factory=lambda: _env_bool("AUTH_ENABLED", False))
    auth_tokens: list[str] = field(
        default_factory=lambda: _env_csv(
            "AUTH_TOKENS",
            ["local-dev-token:local-operator:operator|engineering:mfa"],
        )
    )
    mfa_required_actions: list[str] = field(
        default_factory=lambda: _env_csv(
            "MFA_REQUIRED_ACTIONS",
            ["enable_live_trading", "engage_kill_switch"],
        )
    )
    secrets_backend: str = field(default_factory=lambda: _env("SECRETS_BACKEND", "env"))
    secrets_file: str | None = field(default_factory=lambda: os.getenv("SECRETS_FILE") or None)

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"prod", "production"}


def load_settings() -> Settings:
    return Settings()
