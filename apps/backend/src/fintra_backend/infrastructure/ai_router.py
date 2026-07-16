from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI

from fintra_backend.domain.models import AiDecision, MarketContext, SignalAction, StrategyId
from fintra_backend.settings import AIProvider, AISettings


PRICING_PER_MILLION: dict[AIProvider, dict[str, tuple[float, float]]] = {
    AIProvider.OPENAI: {
        'gpt-4o': (2.50, 10.00),
        'gpt-4o-mini': (0.15, 0.60),
    },
    AIProvider.DEEPSEEK: {
        'deepseek-chat': (0.14, 0.28),
        'deepseek-reasoner': (0.55, 2.19),
    },
    AIProvider.GITHUB: {
        'openai/gpt-4o': (2.50, 10.00),
        'openai/gpt-4o-mini': (0.15, 0.60),
        'openai/o4-mini': (1.10, 4.40),
        'deepseek/deepseek-chat-v3-0324': (0.14, 0.28),
    },
}


@dataclass(frozen=True)
class AIRouterResult:
    decision: AiDecision
    recommended_action: SignalAction
    thesis: str
    invalidation: str
    max_holding_minutes: int
    model_name: str
    provider_owner: str
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float
    used_fallback: bool


class OpenAIStrategyRouter:
    def __init__(self, settings: AISettings) -> None:
        self.settings = settings
        self.client = None
        if settings.enabled:
            self.client = OpenAI(
                api_key=settings.api_key,
                base_url=settings.base_url,
                timeout=settings.timeout_seconds,
            )

    def route(
        self,
        market_context: MarketContext,
        fallback_decision: AiDecision,
        researcher_context: str | None = None,
    ) -> AIRouterResult:
        if not self.settings.enabled or self.client is None or self.settings.provider is None:
            return AIRouterResult(
                decision=fallback_decision,
                recommended_action=SignalAction.HOLD,
                thesis='AI disabled; deterministic fallback used',
                invalidation='N/A',
                max_holding_minutes=0,
                model_name='deterministic-fallback',
                provider_owner='Local Rule Engine',
                prompt_tokens=0,
                completion_tokens=0,
                cost_usd=0.0,
                used_fallback=True,
            )

        system_prompt = (
            'You are an intraday strategy and action router. Reply with JSON only: '
            '{"recommended_strategy":"mean_reversion|trend_following","recommended_action":"BUY|SELL|HOLD",'
            '"confidence":0..1,"regime":"...","explanation":"...","thesis":"...",'
            '"invalidation":"...","max_holding_minutes":integer}.'
        )
        user_prompt = (
            f'Context: volatility={market_context.volatility.value}, trend={market_context.trend.value}, '
            f'volume_ratio={market_context.volume_ratio:.3f}, timeframe={market_context.timeframe}. '
            'Choose one strategy and include concise reasoning.'
        )
        if researcher_context:
            user_prompt = f'{user_prompt}\nResearcher context: {researcher_context}'

        try:
            response = self.client.chat.completions.create(
                model=self.settings.model,
                temperature=self.settings.temperature,
                max_tokens=self.settings.max_tokens,
                response_format={'type': 'json_object'},
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt},
                ],
            )

            payload = response.choices[0].message.content if response.choices else None
            if not payload:
                raise ValueError('Empty response payload')

            parsed = json.loads(payload)
            strategy_value = str(parsed.get('recommended_strategy', fallback_decision.recommendedStrategy.value))
            try:
                strategy = StrategyId(strategy_value)
            except ValueError:
                strategy = fallback_decision.recommendedStrategy

            action_value = str(parsed.get('recommended_action', SignalAction.HOLD.value))
            try:
                recommended_action = SignalAction(action_value)
            except ValueError:
                recommended_action = SignalAction.HOLD

            confidence_raw = float(parsed.get('confidence', fallback_decision.confidence))
            confidence = max(0.0, min(1.0, confidence_raw))
            regime = str(parsed.get('regime', fallback_decision.regime))
            explanation = str(parsed.get('explanation', fallback_decision.explanation))
            thesis = str(parsed.get('thesis', explanation))
            invalidation = str(parsed.get('invalidation', 'No invalidation condition provided'))
            max_holding_minutes = int(parsed.get('max_holding_minutes', 60))

            usage = response.usage
            prompt_tokens = int(usage.prompt_tokens) if usage and usage.prompt_tokens is not None else 0
            completion_tokens = int(usage.completion_tokens) if usage and usage.completion_tokens is not None else 0

            cost_usd = self._compute_cost(
                provider=self.settings.provider,
                model_name=self.settings.model,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
            )

            return AIRouterResult(
                decision=AiDecision(
                    recommendedStrategy=strategy,
                    confidence=confidence,
                    regime=regime,
                    explanation=explanation,
                ),
                recommended_action=recommended_action,
                thesis=thesis,
                invalidation=invalidation,
                max_holding_minutes=max(0, max_holding_minutes),
                model_name=self.settings.model,
                provider_owner=self.settings.owner_label or 'Unknown Provider',
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost_usd=cost_usd,
                used_fallback=False,
            )
        except Exception as error:
            return AIRouterResult(
                decision=AiDecision(
                    recommendedStrategy=fallback_decision.recommendedStrategy,
                    confidence=fallback_decision.confidence,
                    regime=fallback_decision.regime,
                    explanation=f'{fallback_decision.explanation} (fallback reason: {error})',
                ),
                recommended_action=SignalAction.HOLD,
                thesis='Fallback decision used due to AI request failure',
                invalidation='N/A',
                max_holding_minutes=0,
                model_name=self.settings.model or 'unknown-model',
                provider_owner=self.settings.owner_label or 'Unknown Provider',
                prompt_tokens=0,
                completion_tokens=0,
                cost_usd=0.0,
                used_fallback=True,
            )

    def _compute_cost(self, provider: AIProvider, model_name: str, prompt_tokens: int, completion_tokens: int) -> float:
        provider_prices = PRICING_PER_MILLION.get(provider, {})
        rates = provider_prices.get(model_name)
        if rates is None:
            return 0.0

        input_per_million, output_per_million = rates
        return (prompt_tokens / 1_000_000) * input_per_million + (completion_tokens / 1_000_000) * output_per_million
