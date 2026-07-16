from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fintra_backend.domain.models import (
    AiActivityEvent,
    AiActivityTone,
    AiDecisionLineageRecord,
    AiTelemetryEvent,
    BrokerAction,
    BrokerActionStatus,
    ExecutionIntent,
    ExecutionIntentStatus,
    LiquidationProgress,
    LiquidationSlice,
    LiquidationSliceStatus,
    MarketContext,
    MarketFeatures,
    MarketTrend,
    MarketVolatility,
    PortfolioSnapshot,
    PositionSide,
    PositionSummary,
    SignalAction,
    StrategyId,
    SystemState,
    SystemStatus,
    TradeDirection,
    TradeRecord,
    TradeStatus,
    TradingEnvironment,
)
from fintra_backend.domain.services import compute_ai_request_cost, schedule_orderly_liquidation


class SQLiteTradingStore:
    def __init__(self, database_path: str | None = None) -> None:
        self.database_path = self._resolve_database_path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()
        self._seed_defaults_if_empty()

    @property
    def system_status(self) -> SystemStatus:
        with self._connect() as connection:
            row = connection.execute(
                'SELECT current_state, active_strategy, environment, updated_at FROM system_state WHERE id = 1'
            ).fetchone()

        if row is None:
            raise RuntimeError('system_state row is missing')

        return SystemStatus(
            currentState=SystemState(row['current_state']),
            activeStrategy=StrategyId(row['active_strategy']),
            environment=TradingEnvironment(row['environment']),
            updatedAt=row['updated_at'],
        )

    @property
    def portfolio(self) -> PortfolioSnapshot:
        with self._connect() as connection:
            row = connection.execute(
                'SELECT timestamp, equity, gross_profit, net_profit, ai_cost_usd, session_net_value '
                'FROM portfolio_metrics ORDER BY timestamp DESC LIMIT 1'
            ).fetchone()

        if row is None:
            raise RuntimeError('portfolio_metrics is empty')

        return PortfolioSnapshot(
            timestamp=row['timestamp'],
            equity=row['equity'],
            grossProfit=row['gross_profit'],
            netProfit=row['net_profit'],
            aiCostUsd=row['ai_cost_usd'],
            sessionNetValue=row['session_net_value'],
        )

    @property
    def positions(self) -> list[PositionSummary]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT symbol, side, shares, entry_price, last_price, unrealized_pnl FROM positions ORDER BY symbol'
            ).fetchall()

        return [
            PositionSummary(
                symbol=row['symbol'],
                side=PositionSide(row['side']),
                shares=row['shares'],
                entryPrice=row['entry_price'],
                lastPrice=row['last_price'],
                unrealizedPnl=row['unrealized_pnl'],
            )
            for row in rows
        ]

    @property
    def trades(self) -> list[TradeRecord]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT id, symbol, direction, price, shares, status, timestamp '
                'FROM trades ORDER BY timestamp DESC'
            ).fetchall()

        return [
            TradeRecord(
                id=str(row['id']),
                symbol=row['symbol'],
                direction=TradeDirection(row['direction']),
                price=row['price'],
                shares=row['shares'],
                status=TradeStatus(row['status']),
                timestamp=row['timestamp'],
            )
            for row in rows
        ]

    @property
    def telemetry(self) -> list[AiTelemetryEvent]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT id, model_name, provider, prompt_tokens, completion_tokens, cost_usd, timestamp '
                'FROM ai_telemetry_log ORDER BY timestamp DESC LIMIT 60'
            ).fetchall()

        return [
            AiTelemetryEvent(
                id=str(row['id']),
                modelName=row['model_name'],
                provider=row['provider'],
                promptTokens=row['prompt_tokens'],
                completionTokens=row['completion_tokens'],
                costUsd=row['cost_usd'],
                timestamp=row['timestamp'],
            )
            for row in rows
        ]

    @property
    def ai_activity(self) -> list[AiActivityEvent]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT id, role, stage, message, tone, timestamp FROM ai_activity_stream ORDER BY timestamp DESC LIMIT 60'
            ).fetchall()

        return [
            AiActivityEvent(
                id=str(row['id']),
                role=row['role'],
                stage=row['stage'],
                message=row['message'],
                tone=AiActivityTone(row['tone']),
                timestamp=row['timestamp'],
            )
            for row in rows
        ]

    @property
    def total_ai_cost_usd(self) -> float:
        with self._connect() as connection:
            row = connection.execute('SELECT COALESCE(SUM(cost_usd), 0.0) AS total_cost FROM ai_telemetry_log').fetchone()
        if row is None:
            return 0.0
        return float(row['total_cost'])

    @property
    def market_context(self) -> MarketContext:
        with self._connect() as connection:
            row = connection.execute(
                'SELECT volatility, trend, volume_ratio, timeframe FROM market_context WHERE id = 1'
            ).fetchone()

        if row is None:
            raise RuntimeError('market_context row is missing')

        return MarketContext(
            volatility=MarketVolatility(row['volatility']),
            trend=MarketTrend(row['trend']),
            volume_ratio=row['volume_ratio'],
            timeframe=row['timeframe'],
        )

    def save_market_context(self, context: MarketContext) -> None:
        with self._connect() as connection:
            connection.execute(
                'UPDATE market_context SET volatility = ?, trend = ?, volume_ratio = ?, timeframe = ? WHERE id = 1',
                (context.volatility.value, context.trend.value, context.volume_ratio, context.timeframe),
            )
            connection.commit()

    def add_market_observation(self, *, symbol: str, price: float, volume: float, timestamp: str) -> None:
        with self._connect() as connection:
            connection.execute(
                'INSERT INTO market_observations (symbol, price, volume, timestamp) VALUES (?, ?, ?, ?)',
                (symbol, price, volume, timestamp),
            )
            connection.commit()

    def update_position_mark_price(self, *, symbol: str, price: float) -> None:
        with self._connect() as connection:
            row = connection.execute(
                'SELECT shares, entry_price FROM positions WHERE symbol = ?',
                (symbol,),
            ).fetchone()
            if row is None:
                return
            connection.execute(
                'UPDATE positions SET last_price = ?, unrealized_pnl = ? WHERE symbol = ?',
                (price, (price - row['entry_price']) * row['shares'], symbol),
            )
            connection.commit()

    def recent_market_observations(self, *, symbol: str, limit: int = 40) -> list[tuple[str, float, float]]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT timestamp, price, volume FROM market_observations WHERE symbol = ? ORDER BY timestamp DESC LIMIT ?',
                (symbol, limit),
            ).fetchall()

        return [(row['timestamp'], row['price'], row['volume']) for row in reversed(rows)]

    def latest_market_observation_timestamp(self, *, symbol: str) -> str | None:
        with self._connect() as connection:
            row = connection.execute(
                'SELECT timestamp FROM market_observations WHERE symbol = ? ORDER BY timestamp DESC LIMIT 1',
                (symbol,),
            ).fetchone()

        if row is None:
            return None
        return row['timestamp']

    def position_shares(self, *, symbol: str) -> int:
        with self._connect() as connection:
            row = connection.execute('SELECT shares FROM positions WHERE symbol = ?', (symbol,)).fetchone()

        if row is None:
            return 0
        return int(row['shares'])

    def latest_execution_intent_timestamp(self, *, symbol: str, action: str) -> str | None:
        with self._connect() as connection:
            row = connection.execute(
                'SELECT created_at FROM execution_intents WHERE symbol = ? AND action = ? ORDER BY created_at DESC LIMIT 1',
                (symbol, action),
            ).fetchone()

        if row is None:
            return None
        return row['created_at']

    @property
    def recent_decisions(self) -> list[AiDecisionLineageRecord]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT id, strategy, action, confidence, regime, explanation, thesis, invalidation, max_holding_minutes, '
                'policy_accepted, policy_reason, model_name, provider, used_fallback, timestamp '
                'FROM ai_decision_log ORDER BY timestamp DESC LIMIT 10'
            ).fetchall()

        return [
            AiDecisionLineageRecord(
                id=str(row['id']),
                strategy=StrategyId(row['strategy']),
                action=SignalAction(row['action']),
                confidence=row['confidence'],
                regime=row['regime'],
                explanation=row['explanation'],
                thesis=row['thesis'],
                invalidation=row['invalidation'],
                maxHoldingMinutes=row['max_holding_minutes'],
                policyAccepted=bool(row['policy_accepted']),
                policyReason=row['policy_reason'],
                modelName=row['model_name'],
                provider=row['provider'],
                usedFallback=bool(row['used_fallback']),
                timestamp=row['timestamp'],
            )
            for row in rows
        ]

    @property
    def execution_intents(self) -> list[ExecutionIntent]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT id, strategy, action, symbol, shares, confidence, status, policy_reason, thesis, invalidation, created_at, updated_at '
                'FROM execution_intents ORDER BY created_at DESC LIMIT 12'
            ).fetchall()

        return [
            ExecutionIntent(
                id=str(row['id']),
                strategy=StrategyId(row['strategy']),
                action=SignalAction(row['action']),
                symbol=row['symbol'],
                shares=row['shares'],
                confidence=row['confidence'],
                status=ExecutionIntentStatus(row['status']),
                policyReason=row['policy_reason'],
                thesis=row['thesis'],
                invalidation=row['invalidation'],
                createdAt=row['created_at'],
                updatedAt=row['updated_at'],
            )
            for row in rows
        ]

    @property
    def broker_actions(self) -> list[BrokerAction]:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT id, intent_id, broker, action, symbol, shares, status, fill_price, error_message, timestamp '
                'FROM broker_actions ORDER BY timestamp DESC LIMIT 12'
            ).fetchall()

        return [
            BrokerAction(
                id=str(row['id']),
                intentId=str(row['intent_id']),
                broker=row['broker'],
                action=SignalAction(row['action']),
                symbol=row['symbol'],
                shares=row['shares'],
                status=BrokerActionStatus(row['status']),
                fillPrice=row['fill_price'],
                errorMessage=row['error_message'],
                timestamp=row['timestamp'],
            )
            for row in rows
        ]

    def create_execution_intent(
        self,
        *,
        strategy: str,
        action: str,
        symbol: str,
        shares: int,
        confidence: float,
        policy_reason: str,
        thesis: str,
        invalidation: str,
    ) -> int:
        now = datetime.now(tz=timezone.utc).isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                'INSERT INTO execution_intents '
                '(strategy, action, symbol, shares, confidence, status, policy_reason, thesis, invalidation, created_at, updated_at) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (
                    strategy,
                    action,
                    symbol,
                    shares,
                    confidence,
                    ExecutionIntentStatus.PENDING.value,
                    policy_reason,
                    thesis,
                    invalidation,
                    now,
                    now,
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def update_execution_intent_status(self, intent_id: int, status: ExecutionIntentStatus) -> None:
        with self._connect() as connection:
            connection.execute(
                'UPDATE execution_intents SET status = ?, updated_at = ? WHERE id = ?',
                (status.value, datetime.now(tz=timezone.utc).isoformat(), intent_id),
            )
            connection.commit()

    def add_broker_action(
        self,
        *,
        intent_id: int,
        broker: str,
        action: str,
        symbol: str,
        shares: int,
        status: BrokerActionStatus,
        fill_price: float | None,
        error_message: str | None,
    ) -> None:
        with self._connect() as connection:
            connection.execute(
                'INSERT INTO broker_actions (intent_id, broker, action, symbol, shares, status, fill_price, error_message, timestamp) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (
                    intent_id,
                    broker,
                    action,
                    symbol,
                    shares,
                    status.value,
                    fill_price,
                    error_message,
                    datetime.now(tz=timezone.utc).isoformat(),
                ),
            )
            connection.commit()

    def execute_order(
        self,
        *,
        symbol: str,
        action: str,
        shares: int,
        price: float,
        timestamp: str,
    ) -> tuple[bool, int, str | None]:
        if shares <= 0:
            return False, 0, 'Order rejected: share quantity must be positive'

        with self._connect() as connection:
            row = connection.execute(
                'SELECT symbol, shares, entry_price, last_price FROM positions WHERE symbol = ?',
                (symbol,),
            ).fetchone()

            if action == TradeDirection.BUY.value:
                current_shares = row['shares'] if row else 0
                current_entry = row['entry_price'] if row else price
                new_shares = current_shares + shares
                weighted_entry = ((current_entry * current_shares) + (price * shares)) / max(1, new_shares)
                if row is None:
                    connection.execute(
                        'INSERT INTO positions (symbol, side, shares, entry_price, last_price, unrealized_pnl) VALUES (?, ?, ?, ?, ?, ?)',
                        (symbol, PositionSide.LONG.value, shares, price, price, 0.0),
                    )
                else:
                    connection.execute(
                        'UPDATE positions SET shares = ?, entry_price = ?, last_price = ?, unrealized_pnl = ? WHERE symbol = ?',
                        (new_shares, weighted_entry, price, (price - weighted_entry) * new_shares, symbol),
                    )

                connection.execute(
                    'INSERT INTO trades (symbol, direction, price, shares, status, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
                    (symbol, TradeDirection.BUY.value, price, shares, TradeStatus.OPEN.value, timestamp),
                )
                connection.commit()
                return True, shares, None

            if row is None or row['shares'] <= 0:
                return False, 0, f'Order rejected: no open shares available for {symbol}'

            filled_shares = min(shares, row['shares'])
            next_shares = row['shares'] - filled_shares
            realized_profit = (price - row['entry_price']) * filled_shares

            if next_shares <= 0:
                connection.execute('DELETE FROM positions WHERE symbol = ?', (symbol,))
            else:
                connection.execute(
                    'UPDATE positions SET shares = ?, last_price = ?, unrealized_pnl = ? WHERE symbol = ?',
                    (next_shares, price, (price - row['entry_price']) * next_shares, symbol),
                )

            portfolio_row = connection.execute(
                'SELECT equity, gross_profit, net_profit, ai_cost_usd, session_net_value '
                'FROM portfolio_metrics ORDER BY timestamp DESC LIMIT 1'
            ).fetchone()
            if portfolio_row is None:
                return False, 0, 'Order rejected: portfolio baseline not available'
            connection.execute(
                'INSERT INTO portfolio_metrics (timestamp, equity, gross_profit, net_profit, ai_cost_usd, session_net_value) VALUES (?, ?, ?, ?, ?, ?)',
                (
                    timestamp,
                    portfolio_row['equity'] + realized_profit,
                    portfolio_row['gross_profit'] + realized_profit,
                    portfolio_row['net_profit'],
                    portfolio_row['ai_cost_usd'],
                    portfolio_row['session_net_value'],
                ),
            )
            connection.execute(
                'INSERT INTO trades (symbol, direction, price, shares, status, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
                (symbol, TradeDirection.SELL.value, price, filled_shares, TradeStatus.CLOSED.value, timestamp),
            )
            connection.commit()
            return True, filled_shares, None

    def save_system_status(self, status: SystemStatus) -> None:
        with self._connect() as connection:
            connection.execute(
                'UPDATE system_state SET current_state = ?, active_strategy = ?, environment = ?, updated_at = ? WHERE id = 1',
                (status.currentState.value, status.activeStrategy.value, status.environment.value, status.updatedAt),
            )
            connection.commit()

    def save_portfolio(self, portfolio: PortfolioSnapshot) -> None:
        with self._connect() as connection:
            connection.execute(
                'INSERT INTO portfolio_metrics (timestamp, equity, gross_profit, net_profit, ai_cost_usd, session_net_value) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                (
                    portfolio.timestamp,
                    portfolio.equity,
                    portfolio.grossProfit,
                    portfolio.netProfit,
                    portfolio.aiCostUsd,
                    portfolio.sessionNetValue,
                ),
            )
            connection.commit()

    def add_ai_telemetry_event(
        self,
        model_name: str,
        provider: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost_usd: float,
    ) -> None:
        with self._connect() as connection:
            connection.execute(
                'INSERT INTO ai_telemetry_log (model_name, provider, prompt_tokens, completion_tokens, cost_usd, timestamp) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                (
                    model_name,
                    provider,
                    prompt_tokens,
                    completion_tokens,
                    cost_usd,
                    datetime.now(tz=timezone.utc).isoformat(),
                ),
            )
            connection.commit()

    def add_ai_activity_event(self, *, role: str, stage: str, message: str, tone: AiActivityTone) -> None:
        with self._connect() as connection:
            connection.execute(
                'INSERT INTO ai_activity_stream (role, stage, message, tone, timestamp) VALUES (?, ?, ?, ?, ?)',
                (
                    role,
                    stage,
                    message,
                    tone.value,
                    datetime.now(tz=timezone.utc).isoformat(),
                ),
            )
            connection.commit()

    def has_recent_role_memory(self, *, role: str, memory_key: str, within_minutes: int) -> bool:
        cutoff = (datetime.now(tz=timezone.utc) - timedelta(minutes=within_minutes)).isoformat()
        with self._connect() as connection:
            row = connection.execute(
                'SELECT 1 FROM ai_role_memory '
                'WHERE role = ? AND memory_key = ? AND last_seen_at >= ? '
                'ORDER BY last_seen_at DESC LIMIT 1',
                (role, memory_key, cutoff),
            ).fetchone()
        return row is not None

    def remember_role_memory(self, *, role: str, memory_key: str, summary: str) -> None:
        now = datetime.now(tz=timezone.utc).isoformat()
        with self._connect() as connection:
            existing = connection.execute(
                'SELECT id, hit_count FROM ai_role_memory WHERE role = ? AND memory_key = ?',
                (role, memory_key),
            ).fetchone()
            if existing is None:
                connection.execute(
                    'INSERT INTO ai_role_memory (role, memory_key, summary, hit_count, created_at, last_seen_at) '
                    'VALUES (?, ?, ?, ?, ?, ?)',
                    (role, memory_key, summary, 1, now, now),
                )
            else:
                connection.execute(
                    'UPDATE ai_role_memory SET summary = ?, hit_count = ?, last_seen_at = ? WHERE id = ?',
                    (summary, int(existing['hit_count']) + 1, now, existing['id']),
                )
            connection.commit()

    def add_ai_decision_record(
        self,
        *,
        strategy: str,
        action: str,
        confidence: float,
        regime: str,
        explanation: str,
        thesis: str,
        invalidation: str,
        max_holding_minutes: int,
        policy_accepted: bool,
        policy_reason: str,
        model_name: str,
        provider: str,
        used_fallback: bool,
    ) -> None:
        with self._connect() as connection:
            connection.execute(
                'INSERT INTO ai_decision_log '
                '(strategy, action, confidence, regime, explanation, thesis, invalidation, max_holding_minutes, '
                'policy_accepted, policy_reason, model_name, provider, used_fallback, timestamp) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (
                    strategy,
                    action,
                    confidence,
                    regime,
                    explanation,
                    thesis,
                    invalidation,
                    max_holding_minutes,
                    int(policy_accepted),
                    policy_reason,
                    model_name,
                    provider,
                    int(used_fallback),
                    datetime.now(tz=timezone.utc).isoformat(),
                ),
            )
            connection.commit()

    def create_liquidation_schedule(self, slices: int = 5, window_minutes: int = 15) -> LiquidationProgress:
        total_shares = sum(position.shares for position in self.positions)
        planned_slices = schedule_orderly_liquidation(total_shares, slices=slices, window_minutes=window_minutes)
        now = datetime.now(tz=timezone.utc)

        with self._connect() as connection:
            connection.execute('DELETE FROM liquidation_schedule')
            for planned in planned_slices:
                delay_minutes = int(planned.scheduledAt.removeprefix('+').removesuffix('m'))
                scheduled_at = (now + timedelta(minutes=delay_minutes)).isoformat()
                connection.execute(
                    'INSERT INTO liquidation_schedule (slice_number, target_shares, actual_shares, status, scheduled_at, executed_at) '
                    'VALUES (?, ?, ?, ?, ?, ?)',
                    (
                        planned.sliceNumber,
                        planned.targetShares,
                        0,
                        LiquidationSliceStatus.PENDING.value,
                        scheduled_at,
                        None,
                    ),
                )
            connection.commit()

        return self.liquidation_progress

    def clear_liquidation_schedule(self) -> None:
        with self._connect() as connection:
            connection.execute('DELETE FROM liquidation_schedule')
            connection.commit()

    def process_due_liquidation(self, now: datetime | None = None) -> LiquidationProgress:
        current_time = now or datetime.now(tz=timezone.utc)
        with self._connect() as connection:
            due_rows = connection.execute(
                'SELECT id, target_shares FROM liquidation_schedule WHERE status = ? AND scheduled_at <= ? ORDER BY slice_number',
                (LiquidationSliceStatus.PENDING.value, current_time.isoformat()),
            ).fetchall()

            for row in due_rows:
                executed_shares = self._sell_from_positions(connection, row['target_shares'], current_time)
                status = LiquidationSliceStatus.EXECUTED.value if executed_shares > 0 else LiquidationSliceStatus.PENDING.value
                executed_at = current_time.isoformat() if executed_shares > 0 else None
                connection.execute(
                    'UPDATE liquidation_schedule SET actual_shares = ?, status = ?, executed_at = ? WHERE id = ?',
                    (executed_shares, status, executed_at, row['id']),
                )

            connection.commit()

        return self.liquidation_progress

    def force_complete_liquidation(self, now: datetime | None = None) -> LiquidationProgress:
        current_time = now or datetime.now(tz=timezone.utc)
        with self._connect() as connection:
            pending_rows = connection.execute(
                'SELECT id, target_shares FROM liquidation_schedule WHERE status = ? ORDER BY slice_number',
                (LiquidationSliceStatus.PENDING.value,),
            ).fetchall()

            for row in pending_rows:
                executed_shares = self._sell_from_positions(connection, row['target_shares'], current_time)
                connection.execute(
                    'UPDATE liquidation_schedule SET actual_shares = ?, status = ?, executed_at = ? WHERE id = ?',
                    (
                        executed_shares,
                        LiquidationSliceStatus.EXECUTED.value,
                        current_time.isoformat(),
                        row['id'],
                    ),
                )

            connection.commit()

        return self.liquidation_progress

    @property
    def liquidation_progress(self) -> LiquidationProgress:
        with self._connect() as connection:
            rows = connection.execute(
                'SELECT slice_number, target_shares, actual_shares, status, scheduled_at, executed_at '
                'FROM liquidation_schedule ORDER BY slice_number'
            ).fetchall()

        slices = [
            LiquidationSlice(
                sliceNumber=row['slice_number'],
                targetShares=row['target_shares'],
                actualShares=row['actual_shares'],
                status=LiquidationSliceStatus(row['status']),
                scheduledAt=row['scheduled_at'],
                executedAt=row['executed_at'],
            )
            for row in rows
        ]

        return LiquidationProgress(
            isActive=any(slice_.status == LiquidationSliceStatus.PENDING for slice_ in slices),
            totalSlices=len(slices),
            executedSlices=sum(1 for slice_ in slices if slice_.status == LiquidationSliceStatus.EXECUTED),
            totalTargetShares=sum(slice_.targetShares for slice_ in slices),
            totalExecutedShares=sum(slice_.actualShares for slice_ in slices),
            slices=slices,
        )

    def _sell_from_positions(self, connection: sqlite3.Connection, target_shares: int, executed_at: datetime) -> int:
        remaining = target_shares
        executed_total = 0
        rows = connection.execute(
            'SELECT symbol, shares, last_price FROM positions WHERE shares > 0 ORDER BY shares DESC, symbol ASC'
        ).fetchall()

        for row in rows:
            if remaining <= 0:
                break

            sell_shares = min(remaining, row['shares'])
            if sell_shares <= 0:
                continue

            next_shares = row['shares'] - sell_shares
            if next_shares <= 0:
                connection.execute('DELETE FROM positions WHERE symbol = ?', (row['symbol'],))
            else:
                connection.execute('UPDATE positions SET shares = ? WHERE symbol = ?', (next_shares, row['symbol']))

            connection.execute(
                'INSERT INTO trades (symbol, direction, price, shares, status, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
                (
                    row['symbol'],
                    TradeDirection.SELL.value,
                    row['last_price'],
                    sell_shares,
                    TradeStatus.CLOSED.value,
                    executed_at.isoformat(),
                ),
            )

            remaining -= sell_shares
            executed_total += sell_shares

        return executed_total

    def _resolve_database_path(self, database_path: str | None) -> Path:
        if database_path is not None:
            return Path(database_path)

        return Path(__file__).resolve().parents[2] / 'data' / 'fintra.sqlite3'

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_database(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                '''
                CREATE TABLE IF NOT EXISTS system_state (
                    id INTEGER PRIMARY KEY,
                    current_state TEXT NOT NULL,
                    active_strategy TEXT NOT NULL,
                    environment TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS portfolio_metrics (
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    equity REAL NOT NULL,
                    gross_profit REAL NOT NULL,
                    net_profit REAL NOT NULL,
                    ai_cost_usd REAL NOT NULL DEFAULT 0,
                    session_net_value REAL NOT NULL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    direction TEXT NOT NULL,
                    price REAL NOT NULL,
                    shares INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS ai_telemetry_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    prompt_tokens INTEGER NOT NULL,
                    completion_tokens INTEGER NOT NULL,
                    cost_usd REAL NOT NULL,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS ai_activity_stream (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL DEFAULT 'orchestrator',
                    stage TEXT NOT NULL,
                    message TEXT NOT NULL,
                    tone TEXT NOT NULL,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS ai_role_memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    memory_key TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    hit_count INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    last_seen_at TEXT NOT NULL,
                    UNIQUE(role, memory_key)
                );

                CREATE TABLE IF NOT EXISTS positions (
                    symbol TEXT PRIMARY KEY,
                    side TEXT NOT NULL,
                    shares INTEGER NOT NULL,
                    entry_price REAL NOT NULL,
                    last_price REAL NOT NULL,
                    unrealized_pnl REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS market_context (
                    id INTEGER PRIMARY KEY,
                    volatility TEXT NOT NULL,
                    trend TEXT NOT NULL,
                    volume_ratio REAL NOT NULL,
                    timeframe TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS market_observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    price REAL NOT NULL,
                    volume REAL NOT NULL,
                    timestamp TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS liquidation_schedule (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slice_number INTEGER NOT NULL,
                    target_shares INTEGER NOT NULL,
                    actual_shares INTEGER NOT NULL DEFAULT 0,
                    status TEXT NOT NULL,
                    scheduled_at TEXT NOT NULL,
                    executed_at TEXT
                );

                CREATE TABLE IF NOT EXISTS ai_decision_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy TEXT NOT NULL,
                    action TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    regime TEXT NOT NULL,
                    explanation TEXT NOT NULL,
                    thesis TEXT NOT NULL,
                    invalidation TEXT NOT NULL,
                    max_holding_minutes INTEGER NOT NULL,
                    policy_accepted INTEGER NOT NULL,
                    policy_reason TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    used_fallback INTEGER NOT NULL,
                    timestamp TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS execution_intents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    strategy TEXT NOT NULL,
                    action TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    shares INTEGER NOT NULL,
                    confidence REAL NOT NULL,
                    status TEXT NOT NULL,
                    policy_reason TEXT NOT NULL,
                    thesis TEXT NOT NULL,
                    invalidation TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS broker_actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    intent_id INTEGER NOT NULL,
                    broker TEXT NOT NULL,
                    action TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    shares INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    fill_price REAL,
                    error_message TEXT,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY(intent_id) REFERENCES execution_intents(id)
                );
                '''
            )
            try:
                connection.execute(
                    "ALTER TABLE ai_activity_stream ADD COLUMN role TEXT NOT NULL DEFAULT 'orchestrator'"
                )
            except sqlite3.OperationalError:
                pass
            connection.commit()

    def _seed_defaults_if_empty(self) -> None:
        now = datetime.now(tz=timezone.utc)
        with self._connect() as connection:
            system_state_count = connection.execute('SELECT COUNT(*) FROM system_state').fetchone()[0]
            if system_state_count == 0:
                connection.execute(
                    'INSERT INTO system_state (id, current_state, active_strategy, environment, updated_at) VALUES (?, ?, ?, ?, ?)',
                    (1, SystemState.OFF.value, StrategyId.MEAN_REVERSION.value, TradingEnvironment.LIVE.value, now.isoformat()),
                )

            portfolio_count = connection.execute('SELECT COUNT(*) FROM portfolio_metrics').fetchone()[0]
            if portfolio_count == 0:
                connection.execute(
                    'INSERT INTO portfolio_metrics (timestamp, equity, gross_profit, net_profit, ai_cost_usd, session_net_value) VALUES (?, ?, ?, ?, ?, ?)',
                    (now.isoformat(), 102_450.25, 2_450.25, 1_764.18, 0.0, 101_764.18),
                )

            positions_count = connection.execute('SELECT COUNT(*) FROM positions').fetchone()[0]
            if positions_count == 0:
                connection.executemany(
                    'INSERT INTO positions (symbol, side, shares, entry_price, last_price, unrealized_pnl) VALUES (?, ?, ?, ?, ?, ?)',
                    [
                        ('SPY', PositionSide.LONG.value, 120, 615.12, 617.44, 278.40),
                        ('QQQ', PositionSide.LONG.value, 40, 544.33, 540.12, -168.40),
                    ],
                )

            trades_count = connection.execute('SELECT COUNT(*) FROM trades').fetchone()[0]
            if trades_count == 0:
                connection.executemany(
                    'INSERT INTO trades (symbol, direction, price, shares, status, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
                    [
                        ('SPY', TradeDirection.BUY.value, 615.12, 120, TradeStatus.OPEN.value, now.isoformat()),
                        ('XLK', TradeDirection.SELL.value, 238.55, 60, TradeStatus.CLOSED.value, (now - timedelta(minutes=15)).isoformat()),
                    ],
                )

            telemetry_count = connection.execute('SELECT COUNT(*) FROM ai_telemetry_log').fetchone()[0]
            if telemetry_count == 0:
                connection.executemany(
                    'INSERT INTO ai_telemetry_log (model_name, provider, prompt_tokens, completion_tokens, cost_usd, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
                    [
                        (
                            'gpt-4o',
                            'OpenAI',
                            1800,
                            420,
                            compute_ai_request_cost('gpt-4o', 1800, 420),
                            (now - timedelta(seconds=45)).isoformat(),
                        ),
                        (
                            'gemini-1.5-flash',
                            'Google',
                            2400,
                            540,
                            compute_ai_request_cost('gemini-1.5-flash', 2400, 540),
                            (now - timedelta(seconds=90)).isoformat(),
                        ),
                    ],
                )

            market_context_count = connection.execute('SELECT COUNT(*) FROM market_context').fetchone()[0]
            if market_context_count == 0:
                connection.execute(
                    'INSERT INTO market_context (id, volatility, trend, volume_ratio, timeframe) VALUES (?, ?, ?, ?, ?)',
                    (1, MarketVolatility.HIGH.value, MarketTrend.STRONG.value, 1.8, '5m'),
                )

            observation_count = connection.execute('SELECT COUNT(*) FROM market_observations').fetchone()[0]
            if observation_count == 0:
                seed_rows: list[tuple[str, float, float, str]] = []
                for index in range(30):
                    observed_at = (now - timedelta(seconds=(30 - index))).isoformat()
                    seed_rows.append(('SPY', 615.00 + index * 0.06, 1_000_000 + index * 20_000, observed_at))
                    seed_rows.append(('QQQ', 540.00 + index * 0.04, 850_000 + index * 15_000, observed_at))
                connection.executemany(
                    'INSERT INTO market_observations (symbol, price, volume, timestamp) VALUES (?, ?, ?, ?)',
                    seed_rows,
                )

            connection.commit()