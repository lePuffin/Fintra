from __future__ import annotations

import math
from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo

from fintra_backend.domain.models import (
    AiDecision,
    LiquidationSlice,
    LiquidationSliceStatus,
    MarketContext,
    MarketFeatures,
    MarketTrend,
    MarketVolatility,
    MeanReversionInput,
    SignalAction,
    StrategyId,
    StrategySignal,
    SystemState,
    TrendFollowingInput,
)


VALID_TRANSITIONS: dict[SystemState, set[SystemState]] = {
    SystemState.OFF: {SystemState.RUNNING},
    SystemState.RUNNING: {SystemState.PAUSED, SystemState.STOPPING, SystemState.OFF},
    SystemState.PAUSED: {SystemState.RUNNING, SystemState.STOPPING, SystemState.OFF},
    SystemState.STOPPING: {SystemState.OFF, SystemState.PAUSED, SystemState.RUNNING},
}


MODEL_RATES: dict[str, tuple[float, float]] = {
    'gemini-1.5-flash': (0.075 / 1_000_000, 0.30 / 1_000_000),
    'gpt-4o': (2.50 / 1_000_000, 10.00 / 1_000_000),
}


def assert_valid_transition(current_state: SystemState, next_state: SystemState) -> None:
    if current_state == next_state:
        return

    if next_state not in VALID_TRANSITIONS[current_state]:
        raise ValueError(f'Invalid state transition from {current_state} to {next_state}')


def compute_portuguese_net_profit(gross_profit: float) -> float:
    if gross_profit <= 0:
        return gross_profit
    return gross_profit * (1 - 0.28)


def compute_ai_request_cost(model_name: str, prompt_tokens: int, completion_tokens: int) -> float:
    rates = MODEL_RATES.get(model_name)
    if rates is None:
        return 0.0

    input_rate, output_rate = rates
    return prompt_tokens * input_rate + completion_tokens * output_rate


def compute_session_net_value(initial_capital: float, net_profit: float, total_ai_cost_usd: float) -> float:
    return initial_capital + net_profit - total_ai_cost_usd


def evaluate_mean_reversion_signal(strategy_input: MeanReversionInput, timeframe: str) -> StrategySignal:
    oversold_break = strategy_input.current_price < strategy_input.lower_band and strategy_input.rsi14 < 30
    if oversold_break:
        reason = (
            f'Price broke below lower Bollinger band with RSI {strategy_input.rsi14:.1f}; '
            f'target mean {strategy_input.middle_average:.2f}'
        )
        return StrategySignal(
            strategy=StrategyId.MEAN_REVERSION,
            action=SignalAction.BUY,
            timeframe=timeframe,
            reason=reason,
        )

    return StrategySignal(
        strategy=StrategyId.MEAN_REVERSION,
        action=SignalAction.HOLD,
        timeframe=timeframe,
        reason='No oversold mean-reversion setup is active',
    )


def evaluate_trend_following_signal(strategy_input: TrendFollowingInput, timeframe: str) -> StrategySignal:
    high_momentum = strategy_input.volatility.value == 'HIGH' and strategy_input.trend.value == 'STRONG'
    strong_volume = strategy_input.volume >= strategy_input.volume_average_20 * 1.5

    if high_momentum and strong_volume and strategy_input.close > strategy_input.upper_donchian:
        return StrategySignal(
            strategy=StrategyId.TREND_FOLLOWING,
            action=SignalAction.BUY,
            timeframe=timeframe,
            reason='High-volatility breakout above Donchian channel with strong confirmation volume',
        )

    if strong_volume and strategy_input.close < strategy_input.lower_donchian:
        return StrategySignal(
            strategy=StrategyId.TREND_FOLLOWING,
            action=SignalAction.SELL,
            timeframe=timeframe,
            reason='Breakdown below Donchian channel with strong confirmation volume',
        )

    return StrategySignal(
        strategy=StrategyId.TREND_FOLLOWING,
        action=SignalAction.HOLD,
        timeframe=timeframe,
        reason='No validated trend-following breakout is active',
    )


def route_strategy_with_ai(market_context: MarketContext) -> AiDecision:
    if market_context.volatility.value == 'HIGH' and market_context.trend.value == 'STRONG':
        return AiDecision(
            recommendedStrategy=StrategyId.TREND_FOLLOWING,
            confidence=0.83,
            regime=f'{market_context.volatility.value} volatility / {market_context.trend.value} trend',
            explanation='Python AI router prefers momentum participation because volatility and trend strength both exceed the mean-reversion profile.',
        )

    return AiDecision(
        recommendedStrategy=StrategyId.MEAN_REVERSION,
        confidence=0.74,
        regime=f'{market_context.volatility.value} volatility / {market_context.trend.value} trend',
        explanation='Python AI router prefers mean reversion because the market context looks range-bound enough to fade short-term overextension.',
    )


def evaluate_ai_action_policy(
    *,
    system_state: SystemState,
    action: SignalAction,
    confidence: float,
    minimum_confidence: float,
) -> tuple[bool, str]:
    if action == SignalAction.HOLD:
        return True, 'Action HOLD accepted'

    if system_state != SystemState.RUNNING:
        return False, f'Action blocked: system state is {system_state.value}, must be RUNNING'

    if confidence < minimum_confidence:
        return False, f'Action blocked: confidence {confidence:.2f} below threshold {minimum_confidence:.2f}'

    return True, 'Action approved by policy gate'


def compute_market_features(
    *,
    symbol: str,
    observations: list[tuple[str, float, float]],
    fallback_price: float,
) -> MarketFeatures:
    if not observations:
        return MarketFeatures(
            symbol=symbol,
            timestamp='1970-01-01T00:00:00+00:00',
            lastPrice=fallback_price,
            ema20=fallback_price,
            bollingerLower=fallback_price,
            rsi14=50.0,
            donchianUpper=fallback_price,
            donchianLower=fallback_price,
            volume=0.0,
            volumeAverage20=0.0,
        )

    prices = [price for _, price, _ in observations]
    volumes = [volume for _, _, volume in observations]
    timestamp = observations[-1][0]
    last_price = prices[-1]

    ema_period = 20
    smoothing = 2 / (ema_period + 1)
    ema = prices[0]
    for price in prices[1:]:
        ema = (price - ema) * smoothing + ema

    window = prices[-20:]
    mean_price = sum(window) / len(window)
    variance = sum((price - mean_price) ** 2 for price in window) / len(window)
    std_dev = math.sqrt(variance)

    deltas = [prices[index] - prices[index - 1] for index in range(1, len(prices))]
    gains = [delta for delta in deltas[-14:] if delta > 0]
    losses = [-delta for delta in deltas[-14:] if delta < 0]
    avg_gain = sum(gains) / max(1, len(gains))
    avg_loss = sum(losses) / max(1, len(losses))
    if avg_loss == 0 and avg_gain == 0:
        rsi14 = 50.0
    elif avg_loss == 0:
        rsi14 = 100.0
    else:
        strength = avg_gain / avg_loss
        rsi14 = 100 - (100 / (1 + strength))

    return MarketFeatures(
        symbol=symbol,
        timestamp=timestamp,
        lastPrice=last_price,
        ema20=ema,
        bollingerLower=mean_price - 2 * std_dev,
        rsi14=rsi14,
        donchianUpper=max(window),
        donchianLower=min(window),
        volume=volumes[-1],
        volumeAverage20=sum(volumes[-20:]) / min(20, len(volumes)),
    )


def derive_market_context_from_features(features: MarketFeatures, timeframe: str) -> MarketContext:
    trend = MarketTrend.STRONG if features.lastPrice >= features.ema20 else MarketTrend.SIDEWAYS
    volatility = (
        MarketVolatility.HIGH
        if features.ema20 > 0 and abs(features.donchianUpper - features.donchianLower) / features.ema20 >= 0.015
        else MarketVolatility.LOW
    )

    return MarketContext(
        volatility=volatility,
        trend=trend,
        volume_ratio=(features.volume / features.volumeAverage20) if features.volumeAverage20 > 0 else 1.0,
        timeframe=timeframe,
    )


def select_execution_symbol(strategy: StrategyId) -> str:
    return 'SPY' if strategy == StrategyId.MEAN_REVERSION else 'QQQ'


def estimate_execution_shares(*, equity: float, last_price: float) -> int:
    if last_price <= 0:
        return 0
    budget = max(500.0, equity * 0.02)
    return max(1, int(budget // last_price))


def evaluate_risk_gates(
    *,
    action: SignalAction,
    symbol: str,
    intended_shares: int,
    current_symbol_shares: int,
    total_exposure_usd: float,
    equity_usd: float,
    max_position_shares: int,
    cooldown_seconds: int,
    last_intent_timestamp: str | None,
    enforce_market_hours: bool,
    market_timezone: str,
    market_open_time: str,
    market_close_time: str,
    now_utc: datetime | None = None,
) -> tuple[bool, str]:
    if action == SignalAction.HOLD:
        return True, 'Risk gates bypassed for HOLD action'

    if intended_shares <= 0:
        return False, 'Risk gate blocked: intended share size must be positive'

    if action == SignalAction.BUY and current_symbol_shares + intended_shares > max_position_shares:
        return (
            False,
            f'Risk gate blocked: position limit exceeded for {symbol} '
            f'({current_symbol_shares + intended_shares}>{max_position_shares})',
        )

    if action == SignalAction.SELL and current_symbol_shares <= 0:
        return False, f'Risk gate blocked: no open position available to sell for {symbol}'

    if total_exposure_usd > equity_usd * 1.5:
        return False, 'Risk gate blocked: gross exposure exceeds 150% of equity'

    reference_time = now_utc or datetime.now(tz=timezone.utc)
    if cooldown_seconds > 0 and last_intent_timestamp:
        try:
            last_intent_dt = datetime.fromisoformat(last_intent_timestamp)
            if last_intent_dt.tzinfo is None:
                last_intent_dt = last_intent_dt.replace(tzinfo=timezone.utc)
            elapsed = (reference_time - last_intent_dt.astimezone(timezone.utc)).total_seconds()
            if elapsed < cooldown_seconds:
                return False, f'Risk gate blocked: cooldown active ({int(cooldown_seconds - elapsed)}s remaining)'
        except ValueError:
            pass

    if enforce_market_hours and not _is_market_open(
        at_utc=reference_time,
        market_timezone=market_timezone,
        market_open_time=market_open_time,
        market_close_time=market_close_time,
    ):
        return False, 'Risk gate blocked: outside configured market hours'

    return True, 'Risk gates approved'


def _is_market_open(*, at_utc: datetime, market_timezone: str, market_open_time: str, market_close_time: str) -> bool:
    try:
        zone = ZoneInfo(market_timezone)
    except Exception:
        zone = timezone.utc

    local_now = at_utc.astimezone(zone)
    if local_now.weekday() >= 5:
        return False

    try:
        open_hour, open_minute = market_open_time.split(':', maxsplit=1)
        close_hour, close_minute = market_close_time.split(':', maxsplit=1)
        open_at = time(hour=int(open_hour), minute=int(open_minute))
        close_at = time(hour=int(close_hour), minute=int(close_minute))
    except ValueError:
        return False

    return open_at <= local_now.time() <= close_at


def schedule_orderly_liquidation(total_shares: int, slices: int = 5, window_minutes: int = 15) -> list[LiquidationSlice]:
    if total_shares <= 0 or slices <= 0:
        return []

    base_shares = total_shares // slices
    remainder = total_shares % slices
    interval = max(1, window_minutes // slices)

    planned_slices: list[LiquidationSlice] = []
    for index in range(slices):
        shares = base_shares + (1 if index < remainder else 0)
        if shares <= 0:
            continue

        planned_slices.append(
            LiquidationSlice(
                sliceNumber=index + 1,
                targetShares=shares,
                actualShares=0,
                status=LiquidationSliceStatus.PENDING,
                scheduledAt=f'+{index * interval}m',
                executedAt=None,
            )
        )

    return planned_slices