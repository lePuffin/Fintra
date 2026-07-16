from __future__ import annotations

import threading
from dataclasses import replace
from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo

from fintra_backend.domain.models import (
    AiActivityTone,
    AiDecision,
    BrokerActionStatus,
    DashboardSnapshot,
    ExecutionIntentStatus,
    MeanReversionInput,
    PolicyOutcome,
    PortfolioSnapshot,
    SignalAction,
    StrategyId,
    SystemState,
    SystemStatus,
    TrendFollowingInput,
)
from fintra_backend.domain.services import (
    assert_valid_transition,
    compute_market_features,
    compute_portuguese_net_profit,
    compute_session_net_value,
    derive_market_context_from_features,
    estimate_execution_shares,
    evaluate_ai_action_policy,
    evaluate_mean_reversion_signal,
    evaluate_risk_gates,
    evaluate_trend_following_signal,
    route_strategy_with_ai,
    select_execution_symbol,
)
from fintra_backend.infrastructure.ai_router import OpenAIStrategyRouter
from fintra_backend.infrastructure.market_data import MarketDataFeedAdapter, YahooMarketDataFeedAdapter
from fintra_backend.infrastructure.memory_store import SQLiteTradingStore
from fintra_backend.infrastructure.research_provider import LiveNewsSentimentResearchProvider


class TradingApplication:
    def __init__(
        self,
        store: SQLiteTradingStore,
        ai_router: OpenAIStrategyRouter,
        market_data_feed: MarketDataFeedAdapter | None = None,
        research_provider: LiveNewsSentimentResearchProvider | None = None,
    ) -> None:
        self.store = store
        self.ai_router = ai_router
        self.market_data_feed = market_data_feed or YahooMarketDataFeedAdapter()
        self.research_provider = research_provider
        self._cycle_lock = threading.Lock()
        self._worker: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._last_snapshot: DashboardSnapshot | None = None

    def start_background_inference(self, interval_seconds: float) -> None:
        if interval_seconds <= 0:
            return
        if self._worker and self._worker.is_alive():
            return

        self._stop_event.clear()

        def _loop() -> None:
            while not self._stop_event.is_set():
                try:
                    self.run_inference_cycle()
                except Exception:
                    # Keep loop alive through transient failures.
                    pass
                self._stop_event.wait(interval_seconds)

        self._worker = threading.Thread(target=_loop, daemon=True, name='fintra-inference-loop')
        self._worker.start()

    def stop_background_inference(self) -> None:
        self._stop_event.set()
        if self._worker and self._worker.is_alive():
            self._worker.join(timeout=2)
        self._worker = None

    def get_dashboard_snapshot(self) -> DashboardSnapshot:
        if self._last_snapshot is not None:
            return self._last_snapshot
        return self._build_snapshot_from_store()

    def run_inference_cycle(self) -> DashboardSnapshot:
        with self._cycle_lock:
            return self._run_inference_cycle()

    def _run_inference_cycle(self) -> DashboardSnapshot:
        self._emit_activity('orchestrator', 'cycle', 'Orchestrator to team: new inference cycle started, bring fresh signals and context.')
        system_status = self.store.system_status
        if system_status.currentState == SystemState.STOPPING:
            now_utc = datetime.now(tz=timezone.utc)
            liquidation_progress = self.store.process_due_liquidation(now=now_utc)
            if self._should_force_liquidation_before_market_close(now_utc=now_utc):
                self._emit_activity(
                    'risk_guard',
                    'liquidation',
                    'Risk Guard to Executor: market close is near, accelerate closing remaining positions now.',
                    AiActivityTone.WARN,
                )
                liquidation_progress = self.store.force_complete_liquidation(now=now_utc)
            if liquidation_progress.totalSlices > 0 and not liquidation_progress.isActive:
                self.store.save_system_status(
                    SystemStatus(
                        currentState=SystemState.OFF,
                        activeStrategy=system_status.activeStrategy,
                        environment=system_status.environment,
                        updatedAt=datetime.now(tz=timezone.utc).isoformat(),
                    )
                )
                system_status = self.store.system_status
                self._emit_activity(
                    'risk_guard',
                    'liquidation',
                    'Risk Guard to Orchestrator: liquidation completed, system can return to Ready.',
                    AiActivityTone.SUCCESS,
                )
            else:
                system_status = self.store.system_status
        else:
            liquidation_progress = self.store.liquidation_progress

        market_features = self._refresh_market_features(system_status.activeStrategy)
        context_timeframe = self.store.market_context.timeframe
        market_context = derive_market_context_from_features(market_features, context_timeframe)
        self.store.save_market_context(market_context)

        mean_signal = evaluate_mean_reversion_signal(
            MeanReversionInput(
                current_price=market_features.lastPrice,
                lower_band=market_features.bollingerLower,
                middle_average=market_features.ema20,
                rsi14=market_features.rsi14,
            ),
            timeframe=market_context.timeframe,
        )
        trend_signal = evaluate_trend_following_signal(
            TrendFollowingInput(
                close=market_features.lastPrice,
                upper_donchian=market_features.donchianUpper,
                lower_donchian=market_features.donchianLower,
                volume=market_features.volume,
                volume_average_20=market_features.volumeAverage20,
                volatility=market_context.volatility,
                trend=market_context.trend,
            ),
            timeframe=market_context.timeframe,
        )

        fallback_decision = route_strategy_with_ai(market_context)

        lead_action = SignalAction.HOLD
        if mean_signal.action != SignalAction.HOLD:
            lead_action = mean_signal.action
        elif trend_signal.action != SignalAction.HOLD:
            lead_action = trend_signal.action

        lead_memory_key = (
            f'{market_features.symbol}:{market_context.trend.value}:{market_context.volatility.value}:'
            f'{round(market_features.lastPrice, 2)}:{lead_action.value}'
        )
        lead_is_duplicate = self.store.has_recent_role_memory(role='lead_scout', memory_key=lead_memory_key, within_minutes=20)
        if lead_is_duplicate:
            self._emit_activity(
                'lead_scout',
                'lead',
                f'Lead Scout to Researcher: this {market_features.symbol} lead is already in memory, keep monitoring only.',
            )
        else:
            self._emit_activity(
                'lead_scout',
                'lead',
                f'Lead Scout to Researcher: opening a {lead_action.value} lead on {market_features.symbol} from setup scan.',
                AiActivityTone.INFO if lead_action != SignalAction.HOLD else AiActivityTone.WARN,
            )
        self.store.remember_role_memory(
            role='lead_scout',
            memory_key=lead_memory_key,
            summary=f'Lead {lead_action.value} for {market_features.symbol} at {market_features.lastPrice:.2f}',
        )

        research_brief = None
        if self.research_provider is not None:
            research_brief = self.research_provider.collect(symbol=market_features.symbol, market_context=market_context)

        research_memory_key = (
            research_brief.memory_key
            if research_brief is not None
            else (
                f'{market_features.symbol}:{market_context.trend.value}:{market_context.volatility.value}:'
                f'{round(market_context.volume_ratio, 2)}:{round(market_features.rsi14, 1)}'
            )
        )
        research_duplicate = self.store.has_recent_role_memory(
            role='researcher',
            memory_key=research_memory_key,
            within_minutes=30,
        )
        if research_duplicate:
            self._emit_activity(
                'researcher',
                'research',
                f'Researcher to Strategist: memory hit for {market_features.symbol}, reusing prior sentiment and headline digest.',
            )
        else:
            if research_brief is None:
                sentiment_bias = 'bullish' if market_context.trend.value == 'STRONG' else 'neutral'
                if market_features.rsi14 >= 70:
                    sentiment_bias = 'cautious'
                elif market_features.rsi14 <= 30:
                    sentiment_bias = 'bullish'

                self._emit_activity(
                    'researcher',
                    'research',
                    f'Researcher to Strategist: no live feed available, proxy sentiment for {market_features.symbol} is {sentiment_bias}.',
                )
            else:
                source_flags: list[str] = []
                source_flags.append('news-api' if research_brief.used_live_news else 'news-fallback')
                source_flags.append('finbert' if research_brief.used_live_sentiment else 'sentiment-fallback')
                headline_excerpt = research_brief.headlines[0] if research_brief.headlines else 'No headline'
                self._emit_activity(
                    'researcher',
                    'research',
                    (
                        f'Researcher to Strategist: {market_features.symbol} research from {" + ".join(source_flags)}; '
                        f'sentiment {research_brief.sentiment_label} ({research_brief.sentiment_score:.2f}); '
                        f'top headline: {headline_excerpt}'
                    ),
                )
        self.store.remember_role_memory(
            role='researcher',
            memory_key=research_memory_key,
            summary=(
                research_brief.prompt_context
                if research_brief is not None
                else (
                    f'Context research for {market_features.symbol}: trend {market_context.trend.value}, '
                    f'volatility {market_context.volatility.value}, volume ratio {market_context.volume_ratio:.2f}'
                )
            ),
        )

        strategist_memory_key = (
            f'{system_status.activeStrategy.value}:{mean_signal.action.value}:{trend_signal.action.value}:'
            f'{market_context.trend.value}:{market_context.volatility.value}'
        )
        strategist_duplicate = self.store.has_recent_role_memory(
            role='strategist',
            memory_key=strategist_memory_key,
            within_minutes=20,
        )
        if strategist_duplicate:
            self._emit_activity('strategist', 'analysis', 'Strategist to Decision Maker: memory hit, reusing prior regime interpretation.')
        else:
            self._emit_activity(
                'strategist',
                'analysis',
                f'Strategist to Decision Maker: mean-reversion={mean_signal.action.value}, trend-following={trend_signal.action.value}.',
            )
        self.store.remember_role_memory(
            role='strategist',
            memory_key=strategist_memory_key,
            summary=(
                f'Strategy digest for {system_status.activeStrategy.value}: '
                f'mean {mean_signal.action.value}, trend {trend_signal.action.value}'
            ),
        )

        self._emit_activity('decision_maker', 'analysis', 'Decision Maker: evaluating strategy confidence, equity budget, and policy fit.')
        ai_result = self.ai_router.route(
            market_context,
            fallback_decision,
            researcher_context=research_brief.prompt_context if research_brief is not None else None,
        )
        ai_decision = ai_result.decision
        decision_action = ai_result.recommended_action
        decision_reason_override: str | None = None

        symbol = select_execution_symbol(ai_decision.recommendedStrategy)
        shares = estimate_execution_shares(equity=self.store.portfolio.equity, last_price=market_features.lastPrice)
        decision_memory_key = (
            f'{symbol}:{ai_decision.recommendedStrategy.value}:{decision_action.value}:{round(ai_decision.confidence, 2)}:'
            f'{shares}:{round(market_features.lastPrice, 2)}'
        )
        duplicate_decision = self.store.has_recent_role_memory(
            role='decision_maker',
            memory_key=decision_memory_key,
            within_minutes=15,
        )
        if duplicate_decision and decision_action != SignalAction.HOLD:
            decision_action = SignalAction.HOLD
            decision_reason_override = 'Dropped lead: duplicate decision found in recent memory'
            self._emit_activity(
                'decision_maker',
                'decision',
                'Decision Maker to team: dropping this lead to avoid duplicate execution cycle.',
                AiActivityTone.WARN,
            )
        elif decision_action != SignalAction.HOLD and shares <= 0:
            decision_action = SignalAction.HOLD
            decision_reason_override = 'Dropped lead: no executable share size from available equity'
            self._emit_activity(
                'decision_maker',
                'decision',
                'Decision Maker to team: dropping this lead due to equity constraints and zero executable size.',
                AiActivityTone.WARN,
            )
        else:
            self._emit_activity(
                'decision_maker',
                'decision',
                (
                    f'Decision Maker to Executor: {decision_action.value} via {ai_decision.recommendedStrategy.value} '
                    f'at confidence {ai_decision.confidence:.2f}.'
                ),
                AiActivityTone.SUCCESS if decision_action != SignalAction.HOLD else AiActivityTone.INFO,
            )

        self.store.remember_role_memory(
            role='decision_maker',
            memory_key=decision_memory_key,
            summary=(
                f'Decision {decision_action.value} for {symbol} using {ai_decision.recommendedStrategy.value} '
                f'with confidence {ai_decision.confidence:.2f}'
            ),
        )

        if decision_reason_override is not None:
            ai_result = replace(ai_result, recommended_action=decision_action, thesis=decision_reason_override)

        policy_accepted, policy_reason = evaluate_ai_action_policy(
            system_state=system_status.currentState,
            action=decision_action,
            confidence=ai_decision.confidence,
            minimum_confidence=self.ai_router.settings.minimum_confidence,
        )

        final_policy_accepted = policy_accepted
        final_policy_reason = decision_reason_override or policy_reason

        if decision_action.value != 'HOLD':
            self._emit_activity('executor', 'execution', f'Executor: preparing {decision_action.value} order for {shares} shares of {symbol}.')

            total_exposure = sum(position.shares * position.lastPrice for position in self.store.positions)
            risk_accepted, risk_reason = evaluate_risk_gates(
                action=decision_action,
                symbol=symbol,
                intended_shares=shares,
                current_symbol_shares=self.store.position_shares(symbol=symbol),
                total_exposure_usd=total_exposure,
                equity_usd=self.store.portfolio.equity,
                max_position_shares=self.ai_router.settings.max_position_shares_per_symbol,
                cooldown_seconds=self.ai_router.settings.intent_cooldown_seconds,
                last_intent_timestamp=self.store.latest_execution_intent_timestamp(
                    symbol=symbol,
                    action=decision_action.value,
                ),
                enforce_market_hours=self.ai_router.settings.enforce_market_hours,
                market_timezone=self.ai_router.settings.market_timezone,
                market_open_time=self.ai_router.settings.market_open_time,
                market_close_time=self.ai_router.settings.market_close_time,
            )

            if not final_policy_accepted:
                final_policy_reason = policy_reason
            elif not risk_accepted:
                final_policy_accepted = False
                final_policy_reason = risk_reason
            else:
                final_policy_reason = 'Policy and risk gates approved'

            intent_id = self.store.create_execution_intent(
                strategy=ai_decision.recommendedStrategy.value,
                action=decision_action.value,
                symbol=symbol,
                shares=shares,
                confidence=ai_decision.confidence,
                policy_reason=final_policy_reason,
                thesis=ai_result.thesis,
                invalidation=ai_result.invalidation,
            )

            if not final_policy_accepted:
                self.store.update_execution_intent_status(intent_id, ExecutionIntentStatus.SKIPPED)
                self._emit_activity('risk_guard', 'risk', f'Risk Guard to Executor: order blocked by gate - {final_policy_reason}', AiActivityTone.WARN)
            else:
                self.store.update_execution_intent_status(intent_id, ExecutionIntentStatus.SENT)
                executed, filled_shares, error_message = self.store.execute_order(
                    symbol=symbol,
                    action=decision_action.value,
                    shares=shares,
                    price=market_features.lastPrice,
                    timestamp=datetime.now(tz=timezone.utc).isoformat(),
                )
                if executed:
                    self.store.update_execution_intent_status(intent_id, ExecutionIntentStatus.FILLED)
                    self.store.add_broker_action(
                        intent_id=intent_id,
                        broker='sim-live-gateway' if system_status.environment.value == 'live' else 'sim-paper-broker',
                        action=decision_action.value,
                        symbol=symbol,
                        shares=filled_shares,
                        status=BrokerActionStatus.FILLED,
                        fill_price=market_features.lastPrice,
                        error_message=None,
                    )
                    self._emit_activity(
                        'executor',
                        'execution',
                        f'Executor to team: filled {decision_action.value} {filled_shares} {symbol} at {market_features.lastPrice:.2f}.',
                        AiActivityTone.SUCCESS,
                    )
                else:
                    self.store.update_execution_intent_status(intent_id, ExecutionIntentStatus.REJECTED)
                    self.store.add_broker_action(
                        intent_id=intent_id,
                        broker='sim-live-gateway' if system_status.environment.value == 'live' else 'sim-paper-broker',
                        action=decision_action.value,
                        symbol=symbol,
                        shares=shares,
                        status=BrokerActionStatus.REJECTED,
                        fill_price=None,
                        error_message=error_message,
                    )
                    self._emit_activity(
                        'executor',
                        'execution',
                        f'Executor to team: broker rejected order for {symbol} - {error_message or "Unknown reason"}.',
                        AiActivityTone.WARN,
                    )
        else:
            self._emit_activity('decision_maker', 'decision', 'Decision Maker to team: no order this cycle, keep observing and wait for a better setup.')

        if ai_result.model_name != 'deterministic-fallback':
            self.store.add_ai_telemetry_event(
                model_name=ai_result.model_name,
                provider=ai_result.provider_owner,
                prompt_tokens=ai_result.prompt_tokens,
                completion_tokens=ai_result.completion_tokens,
                cost_usd=ai_result.cost_usd,
            )

        self.store.add_ai_decision_record(
            strategy=ai_decision.recommendedStrategy.value,
            action=decision_action.value,
            confidence=ai_decision.confidence,
            regime=ai_decision.regime,
            explanation=ai_decision.explanation,
            thesis=ai_result.thesis,
            invalidation=ai_result.invalidation,
            max_holding_minutes=ai_result.max_holding_minutes,
            policy_accepted=final_policy_accepted,
            policy_reason=final_policy_reason,
            model_name=ai_result.model_name,
            provider=ai_result.provider_owner,
            used_fallback=ai_result.used_fallback,
        )

        current_portfolio = self.store.portfolio
        total_ai_cost = self.store.total_ai_cost_usd
        net_profit = compute_portuguese_net_profit(current_portfolio.grossProfit)
        initial_capital = current_portfolio.equity - current_portfolio.grossProfit
        session_net_value = compute_session_net_value(initial_capital, net_profit, total_ai_cost)

        refreshed_portfolio = PortfolioSnapshot(
            timestamp=datetime.now(tz=timezone.utc).isoformat(),
            equity=current_portfolio.equity,
            grossProfit=current_portfolio.grossProfit,
            netProfit=net_profit,
            aiCostUsd=total_ai_cost,
            sessionNetValue=session_net_value,
        )
        self.store.save_portfolio(refreshed_portfolio)

        snapshot = DashboardSnapshot(
            system=system_status,
            portfolio=refreshed_portfolio,
            positions=self.store.positions,
            trades=self.store.trades,
            telemetry=self.store.telemetry,
            aiActivity=self.store.ai_activity,
            signals=[mean_signal, trend_signal],
            marketFeatures=market_features,
            aiDecision=ai_decision,
            policyOutcome=PolicyOutcome(
                accepted=final_policy_accepted,
                reason=final_policy_reason,
                minimumConfidence=self.ai_router.settings.minimum_confidence,
                action=decision_action,
            ),
            decisionLineage=self.store.recent_decisions,
            executionIntents=self.store.execution_intents,
            brokerActions=self.store.broker_actions,
            liquidation=liquidation_progress,
        )
        self._last_snapshot = snapshot
        return snapshot

    def initialize_ready_state(self) -> None:
        status = self.store.system_status
        if status.currentState != SystemState.OFF:
            self.store.save_system_status(
                SystemStatus(
                    currentState=SystemState.OFF,
                    activeStrategy=status.activeStrategy,
                    environment=status.environment,
                    updatedAt=datetime.now(tz=timezone.utc).isoformat(),
                )
            )
        self.store.clear_liquidation_schedule()
        self._last_snapshot = None

    def change_system_state(self, next_state: SystemState) -> DashboardSnapshot:
        current_status = self.store.system_status
        assert_valid_transition(current_status.currentState, next_state)

        if current_status.currentState == SystemState.STOPPING and next_state in {SystemState.PAUSED, SystemState.RUNNING}:
            self.store.clear_liquidation_schedule()

        self.store.save_system_status(
            SystemStatus(
                currentState=next_state,
                activeStrategy=current_status.activeStrategy,
                environment=current_status.environment,
                updatedAt=datetime.now(tz=timezone.utc).isoformat(),
            )
        )

        if next_state == SystemState.STOPPING:
            self.store.create_liquidation_schedule(slices=5, window_minutes=15)

        self._last_snapshot = None
        self._trigger_background_cycle()
        return self.get_dashboard_snapshot()

    def change_active_strategy(self, strategy: StrategyId) -> DashboardSnapshot:
        self.store.save_system_status(
            SystemStatus(
                currentState=self.store.system_status.currentState,
                activeStrategy=strategy,
                environment=self.store.system_status.environment,
                updatedAt=datetime.now(tz=timezone.utc).isoformat(),
            )
        )
        self._last_snapshot = None
        self._trigger_background_cycle()
        return self.get_dashboard_snapshot()

    def _trigger_background_cycle(self) -> None:
        if self._cycle_lock.locked():
            return

        def _runner() -> None:
            try:
                self.run_inference_cycle()
            except Exception:
                return

        threading.Thread(target=_runner, daemon=True, name='fintra-manual-refresh').start()

    def _should_force_liquidation_before_market_close(self, *, now_utc: datetime) -> bool:
        settings = self.ai_router.settings
        if not settings.enforce_market_hours:
            return False

        try:
            market_zone = ZoneInfo(settings.market_timezone)
            close_hour, close_minute = settings.market_close_time.split(':', maxsplit=1)
            close_time = time(hour=int(close_hour), minute=int(close_minute))
        except Exception:
            return False

        local_now = now_utc.astimezone(market_zone)
        if local_now.weekday() >= 5:
            return True

        close_at = datetime.combine(local_now.date(), close_time, tzinfo=market_zone)
        minutes_until_close = (close_at - local_now).total_seconds() / 60.0
        return minutes_until_close <= 15

    def _emit_activity(
        self,
        role: str,
        stage: str,
        message: str,
        tone: AiActivityTone = AiActivityTone.INFO,
    ) -> None:
        self.store.add_ai_activity_event(role=role, stage=stage, message=message, tone=tone)

    def _build_snapshot_from_store(self) -> DashboardSnapshot:
        system_status = self.store.system_status
        liquidation_progress = self.store.liquidation_progress
        positions = self.store.positions
        trades = self.store.trades
        telemetry = self.store.telemetry

        symbol = select_execution_symbol(system_status.activeStrategy)
        observations = self.store.recent_market_observations(symbol=symbol, limit=60)
        fallback_price = observations[-1][1] if observations else 500.0
        market_features = compute_market_features(symbol=symbol, observations=observations, fallback_price=fallback_price)
        market_context = derive_market_context_from_features(market_features, self.store.market_context.timeframe)

        mean_signal = evaluate_mean_reversion_signal(
            MeanReversionInput(
                current_price=market_features.lastPrice,
                lower_band=market_features.bollingerLower,
                middle_average=market_features.ema20,
                rsi14=market_features.rsi14,
            ),
            timeframe=market_context.timeframe,
        )
        trend_signal = evaluate_trend_following_signal(
            TrendFollowingInput(
                close=market_features.lastPrice,
                upper_donchian=market_features.donchianUpper,
                lower_donchian=market_features.donchianLower,
                volume=market_features.volume,
                volume_average_20=market_features.volumeAverage20,
                volatility=market_context.volatility,
                trend=market_context.trend,
            ),
            timeframe=market_context.timeframe,
        )

        decisions = self.store.recent_decisions
        if decisions:
            top = decisions[0]
            ai_decision = AiDecision(
                recommendedStrategy=top.strategy,
                confidence=top.confidence,
                regime=top.regime,
                explanation=top.explanation,
            )
            policy_outcome = PolicyOutcome(
                accepted=top.policyAccepted,
                reason=top.policyReason,
                minimumConfidence=self.ai_router.settings.minimum_confidence,
                action=top.action,
            )
        else:
            fallback_decision = route_strategy_with_ai(market_context)
            ai_decision = fallback_decision
            policy_outcome = PolicyOutcome(
                accepted=True,
                reason='No AI lineage yet; using deterministic snapshot fallback',
                minimumConfidence=self.ai_router.settings.minimum_confidence,
                action=SignalAction.HOLD,
            )

        portfolio = self.store.portfolio
        net_profit = compute_portuguese_net_profit(portfolio.grossProfit)
        initial_capital = portfolio.equity - portfolio.grossProfit
        session_net_value = compute_session_net_value(initial_capital, net_profit, self.store.total_ai_cost_usd)
        view_portfolio = PortfolioSnapshot(
            timestamp=portfolio.timestamp,
            equity=portfolio.equity,
            grossProfit=portfolio.grossProfit,
            netProfit=net_profit,
            aiCostUsd=self.store.total_ai_cost_usd,
            sessionNetValue=session_net_value,
        )

        snapshot = DashboardSnapshot(
            system=system_status,
            portfolio=view_portfolio,
            positions=positions,
            trades=trades,
            telemetry=telemetry,
            aiActivity=self.store.ai_activity,
            signals=[mean_signal, trend_signal],
            marketFeatures=market_features,
            aiDecision=ai_decision,
            policyOutcome=policy_outcome,
            decisionLineage=decisions,
            executionIntents=self.store.execution_intents,
            brokerActions=self.store.broker_actions,
            liquidation=liquidation_progress,
        )
        self._last_snapshot = snapshot
        return snapshot

    def _refresh_market_features(self, active_strategy: StrategyId):
        symbol = select_execution_symbol(active_strategy)
        timeframe = self.store.market_context.timeframe
        feed_observations = self.market_data_feed.get_recent_observations(symbol=symbol, timeframe=timeframe, limit=60)

        latest_stored_timestamp = self.store.latest_market_observation_timestamp(symbol=symbol)
        for observation in feed_observations:
            if latest_stored_timestamp is not None and observation.timestamp <= latest_stored_timestamp:
                continue
            self.store.add_market_observation(
                symbol=symbol,
                price=observation.price,
                volume=observation.volume,
                timestamp=observation.timestamp,
            )
            latest_stored_timestamp = observation.timestamp

        observations = self.store.recent_market_observations(symbol=symbol, limit=60)
        fallback_price = observations[-1][1] if observations else 500.0
        if observations:
            self.store.update_position_mark_price(symbol=symbol, price=fallback_price)

        return compute_market_features(symbol=symbol, observations=observations, fallback_price=fallback_price)