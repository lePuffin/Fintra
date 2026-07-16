from __future__ import annotations

import os
from dataclasses import dataclass
from enum import Enum


class AIProvider(str, Enum):
    GITHUB = 'github'
    OPENAI = 'openai'
    DEEPSEEK = 'deepseek'


DEFAULT_BASE_URLS: dict[AIProvider, str] = {
    AIProvider.GITHUB: 'https://models.inference.ai.azure.com',
    AIProvider.OPENAI: 'https://api.openai.com/v1',
    AIProvider.DEEPSEEK: 'https://api.deepseek.com/v1',
}


DEFAULT_OWNER_LABELS: dict[AIProvider, str] = {
    AIProvider.GITHUB: 'GitHub Models',
    AIProvider.OPENAI: 'OpenAI',
    AIProvider.DEEPSEEK: 'DeepSeek',
}


@dataclass(frozen=True)
class AISettings:
    enabled: bool
    provider: AIProvider | None
    api_key: str | None
    base_url: str | None
    model: str | None
    owner_label: str | None
    timeout_seconds: float
    max_tokens: int
    temperature: float
    minimum_confidence: float
    inference_interval_seconds: float
    max_position_shares_per_symbol: int
    intent_cooldown_seconds: int
    enforce_market_hours: bool
    market_timezone: str
    market_open_time: str
    market_close_time: str


@dataclass(frozen=True)
class ResearchSettings:
    news_enabled: bool
    news_api_key: str | None
    news_base_url: str
    news_page_size: int
    finbert_enabled: bool
    finbert_api_token: str | None
    finbert_model_url: str
    timeout_seconds: float


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {'1', 'true', 'yes', 'on'}:
        return True
    if normalized in {'0', 'false', 'no', 'off'}:
        return False
    return default


def load_ai_settings() -> AISettings:
    provider_raw = os.getenv('AI_PROVIDER')
    if not provider_raw:
        return AISettings(
            enabled=False,
            provider=None,
            api_key=None,
            base_url=None,
            model=None,
            owner_label=None,
            timeout_seconds=15.0,
            max_tokens=220,
            temperature=0.2,
            minimum_confidence=0.65,
            inference_interval_seconds=1.0,
            max_position_shares_per_symbol=300,
            intent_cooldown_seconds=30,
            enforce_market_hours=True,
            market_timezone='America/New_York',
            market_open_time='09:30',
            market_close_time='16:00',
        )

    try:
        provider = AIProvider(provider_raw.strip().lower())
    except ValueError as error:
        allowed = ', '.join(provider.value for provider in AIProvider)
        raise ValueError(f'AI_PROVIDER must be one of: {allowed}') from error

    api_key = os.getenv('AI_API_KEY')
    model = os.getenv('AI_MODEL')
    if not api_key:
        raise ValueError('AI_API_KEY is required when AI_PROVIDER is set')
    if not model:
        raise ValueError('AI_MODEL is required when AI_PROVIDER is set')

    base_url = os.getenv('AI_BASE_URL', DEFAULT_BASE_URLS[provider])
    owner_label = os.getenv('AI_OWNER_LABEL', DEFAULT_OWNER_LABELS[provider])

    return AISettings(
        enabled=True,
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
        owner_label=owner_label,
        timeout_seconds=float(os.getenv('AI_TIMEOUT_SECONDS', '15')),
        max_tokens=int(os.getenv('AI_MAX_TOKENS', '220')),
        temperature=float(os.getenv('AI_TEMPERATURE', '0.2')),
        minimum_confidence=float(os.getenv('AI_MIN_CONFIDENCE', '0.65')),
        inference_interval_seconds=float(os.getenv('AI_INFERENCE_INTERVAL_SECONDS', '1.0')),
        max_position_shares_per_symbol=int(os.getenv('RISK_MAX_POSITION_SHARES_PER_SYMBOL', '300')),
        intent_cooldown_seconds=int(os.getenv('RISK_INTENT_COOLDOWN_SECONDS', '30')),
        enforce_market_hours=_parse_bool(os.getenv('RISK_ENFORCE_MARKET_HOURS'), True),
        market_timezone=os.getenv('RISK_MARKET_TIMEZONE', 'America/New_York'),
        market_open_time=os.getenv('RISK_MARKET_OPEN_TIME', '09:30'),
        market_close_time=os.getenv('RISK_MARKET_CLOSE_TIME', '16:00'),
    )


def load_research_settings() -> ResearchSettings:
    return ResearchSettings(
        news_enabled=_parse_bool(os.getenv('RESEARCH_NEWS_ENABLED'), True),
        news_api_key=os.getenv('RESEARCH_NEWS_API_KEY'),
        news_base_url=os.getenv('RESEARCH_NEWS_BASE_URL', 'https://newsapi.org/v2/everything'),
        news_page_size=max(1, int(os.getenv('RESEARCH_NEWS_PAGE_SIZE', '5'))),
        finbert_enabled=_parse_bool(os.getenv('RESEARCH_FINBERT_ENABLED'), True),
        finbert_api_token=os.getenv('RESEARCH_FINBERT_API_TOKEN'),
        finbert_model_url=os.getenv(
            'RESEARCH_FINBERT_MODEL_URL',
            'https://api-inference.huggingface.co/models/ProsusAI/finbert',
        ),
        timeout_seconds=float(os.getenv('RESEARCH_TIMEOUT_SECONDS', '10.0')),
    )
