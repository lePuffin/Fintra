from __future__ import annotations

from dataclasses import dataclass

import httpx

from fintra_backend.domain.models import MarketContext
from fintra_backend.settings import ResearchSettings


@dataclass(frozen=True)
class ResearchBrief:
    symbol: str
    query: str
    headlines: list[str]
    sentiment_label: str
    sentiment_score: float
    used_live_news: bool
    used_live_sentiment: bool

    @property
    def memory_key(self) -> str:
        top_headline = self.headlines[0] if self.headlines else 'no-headline'
        return f'{self.symbol}:{self.sentiment_label}:{top_headline[:80]}'

    @property
    def prompt_context(self) -> str:
        headline_text = '; '.join(self.headlines[:3]) if self.headlines else 'No fresh headlines'
        return (
            f'symbol={self.symbol}, query={self.query}, sentiment={self.sentiment_label} '
            f'(score={self.sentiment_score:.2f}), headlines={headline_text}'
        )


class LiveNewsSentimentResearchProvider:
    def __init__(self, settings: ResearchSettings) -> None:
        self.settings = settings

    def collect(self, *, symbol: str, market_context: MarketContext) -> ResearchBrief:
        query = self._query_for_symbol(symbol)
        headlines, used_live_news = self._fetch_news_headlines(query)
        sentiment_label, sentiment_score, used_live_sentiment = self._score_sentiment(
            symbol=symbol,
            headlines=headlines,
            trend=market_context.trend.value,
        )

        return ResearchBrief(
            symbol=symbol,
            query=query,
            headlines=headlines,
            sentiment_label=sentiment_label,
            sentiment_score=sentiment_score,
            used_live_news=used_live_news,
            used_live_sentiment=used_live_sentiment,
        )

    def _query_for_symbol(self, symbol: str) -> str:
        symbol_aliases: dict[str, str] = {
            'SPY': 'S&P 500 ETF OR SPY',
            'QQQ': 'Nasdaq 100 ETF OR QQQ',
            'IWM': 'Russell 2000 ETF OR IWM',
        }
        return symbol_aliases.get(symbol.upper(), symbol)

    def _fetch_news_headlines(self, query: str) -> tuple[list[str], bool]:
        if not self.settings.news_enabled or not self.settings.news_api_key:
            return [], False

        params = {
            'q': query,
            'language': 'en',
            'sortBy': 'publishedAt',
            'pageSize': self.settings.news_page_size,
        }
        headers = {'X-Api-Key': self.settings.news_api_key}

        try:
            with httpx.Client(timeout=self.settings.timeout_seconds) as client:
                response = client.get(self.settings.news_base_url, params=params, headers=headers)
                response.raise_for_status()
                payload = response.json()
        except Exception:
            return [], False

        articles = payload.get('articles') if isinstance(payload, dict) else None
        if not isinstance(articles, list):
            return [], False

        headlines: list[str] = []
        for article in articles:
            if not isinstance(article, dict):
                continue
            title = article.get('title')
            if isinstance(title, str) and title.strip():
                headlines.append(title.strip())
        return headlines[: self.settings.news_page_size], bool(headlines)

    def _score_sentiment(self, *, symbol: str, headlines: list[str], trend: str) -> tuple[str, float, bool]:
        if not self.settings.finbert_enabled:
            return self._fallback_sentiment(trend), 0.55, False

        input_text = '\n'.join(headlines[:3]) if headlines else f'{symbol} market update with trend={trend}'
        headers: dict[str, str] = {}
        if self.settings.finbert_api_token:
            headers['Authorization'] = f'Bearer {self.settings.finbert_api_token}'

        body = {'inputs': input_text}

        try:
            with httpx.Client(timeout=self.settings.timeout_seconds) as client:
                response = client.post(self.settings.finbert_model_url, headers=headers, json=body)
                response.raise_for_status()
                payload = response.json()
        except Exception:
            return self._fallback_sentiment(trend), 0.55, False

        label, score = self._parse_finbert_payload(payload)
        if label is None:
            return self._fallback_sentiment(trend), 0.55, False

        normalized = label.lower()
        if normalized == 'positive':
            return 'bullish', score, True
        if normalized == 'negative':
            return 'bearish', score, True
        return 'neutral', score, True

    def _parse_finbert_payload(self, payload: object) -> tuple[str | None, float]:
        if isinstance(payload, dict):
            if 'error' in payload:
                return None, 0.0
            if 'label' in payload and 'score' in payload:
                label = payload.get('label')
                score = payload.get('score')
                if isinstance(label, str) and isinstance(score, (int, float)):
                    return label, float(score)

        candidates: list[dict[str, object]] = []
        if isinstance(payload, list):
            if payload and isinstance(payload[0], list):
                for item in payload[0]:
                    if isinstance(item, dict):
                        candidates.append(item)
            else:
                for item in payload:
                    if isinstance(item, dict):
                        candidates.append(item)

        best_label: str | None = None
        best_score = -1.0
        for item in candidates:
            label = item.get('label')
            score = item.get('score')
            if isinstance(label, str) and isinstance(score, (int, float)) and float(score) > best_score:
                best_label = label
                best_score = float(score)

        if best_label is None:
            return None, 0.0
        return best_label, best_score

    def _fallback_sentiment(self, trend: str) -> str:
        if trend.upper() == 'STRONG':
            return 'bullish'
        return 'neutral'
