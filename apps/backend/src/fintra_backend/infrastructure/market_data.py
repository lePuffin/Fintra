from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class MarketObservation:
    symbol: str
    timestamp: str
    price: float
    volume: float


class MarketDataFeedAdapter(Protocol):
    def get_recent_observations(self, *, symbol: str, timeframe: str, limit: int = 60) -> list[MarketObservation]:
        raise NotImplementedError


class YahooMarketDataFeedAdapter:
    _BASE_URL = 'https://query1.finance.yahoo.com/v8/finance/chart/'

    _INTERVAL_BY_TIMEFRAME: dict[str, str] = {
        '1m': '1m',
        '5m': '5m',
        '15m': '15m',
        '30m': '30m',
        '1h': '1h',
    }

    def get_recent_observations(self, *, symbol: str, timeframe: str, limit: int = 60) -> list[MarketObservation]:
        interval = self._INTERVAL_BY_TIMEFRAME.get(timeframe, '1m')
        query = urlencode({'interval': interval, 'range': '1d'})
        request = Request(
            f'{self._BASE_URL}{symbol}?{query}',
            headers={
                'Accept': 'application/json',
                'User-Agent': 'Fintra/0.1 (+https://localhost)',
            },
        )

        try:
            with urlopen(request, timeout=8) as response:
                payload = json.loads(response.read().decode('utf-8'))
        except (TimeoutError, URLError, json.JSONDecodeError, ValueError):
            return []

        result = payload.get('chart', {}).get('result')
        if not isinstance(result, list) or not result:
            return []

        result_item = result[0]
        timestamps = result_item.get('timestamp')
        quote = result_item.get('indicators', {}).get('quote', [])
        quote_item = quote[0] if quote else {}
        closes = quote_item.get('close')
        volumes = quote_item.get('volume')

        if not isinstance(timestamps, list) or not isinstance(closes, list) or not isinstance(volumes, list):
            return []

        observations: list[MarketObservation] = []
        for epoch, close_price, volume in zip(timestamps, closes, volumes):
            if close_price is None or volume is None:
                continue
            try:
                dt = datetime.fromtimestamp(int(epoch), tz=timezone.utc).isoformat()
                observations.append(
                    MarketObservation(
                        symbol=symbol,
                        timestamp=dt,
                        price=float(close_price),
                        volume=float(volume),
                    )
                )
            except (TypeError, ValueError, OSError):
                continue

        if limit <= 0:
            return observations
        return observations[-limit:]
