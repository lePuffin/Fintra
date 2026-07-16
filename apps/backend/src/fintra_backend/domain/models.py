from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class SystemState(str, Enum):
    RUNNING = 'RUNNING'
    PAUSED = 'PAUSED'
    STOPPING = 'STOPPING'
    OFF = 'OFF'


class StrategyId(str, Enum):
    MEAN_REVERSION = 'mean_reversion'
    TREND_FOLLOWING = 'trend_following'


class TradingEnvironment(str, Enum):
    PAPER = 'paper'
    LIVE = 'live'


class TradeDirection(str, Enum):
    BUY = 'BUY'
    SELL = 'SELL'


class TradeStatus(str, Enum):
    OPEN = 'OPEN'
    CLOSED = 'CLOSED'


class PositionSide(str, Enum):
    LONG = 'LONG'
    SHORT = 'SHORT'


class MarketVolatility(str, Enum):
    LOW = 'LOW'
    HIGH = 'HIGH'


class MarketTrend(str, Enum):
    SIDEWAYS = 'SIDEWAYS'
    STRONG = 'STRONG'


class SignalAction(str, Enum):
    BUY = 'BUY'
    SELL = 'SELL'
    HOLD = 'HOLD'


class ExecutionIntentStatus(str, Enum):
    PENDING = 'PENDING'
    SENT = 'SENT'
    FILLED = 'FILLED'
    REJECTED = 'REJECTED'
    SKIPPED = 'SKIPPED'


class BrokerActionStatus(str, Enum):
    SUBMITTED = 'SUBMITTED'
    FILLED = 'FILLED'
    REJECTED = 'REJECTED'


class LiquidationSliceStatus(str, Enum):
    PENDING = 'PENDING'
    EXECUTED = 'EXECUTED'


class SystemStatus(BaseModel):
    currentState: SystemState
    activeStrategy: StrategyId
    environment: TradingEnvironment
    updatedAt: str


class PortfolioSnapshot(BaseModel):
    timestamp: str
    equity: float
    grossProfit: float
    netProfit: float
    aiCostUsd: float
    sessionNetValue: float


class PositionSummary(BaseModel):
    symbol: str
    side: PositionSide
    shares: int
    entryPrice: float
    lastPrice: float
    unrealizedPnl: float


class TradeRecord(BaseModel):
    id: str
    symbol: str
    direction: TradeDirection
    price: float
    shares: int
    status: TradeStatus
    timestamp: str


class AiTelemetryEvent(BaseModel):
    id: str
    modelName: str
    provider: str
    promptTokens: int
    completionTokens: int
    costUsd: float
    timestamp: str


class AiActivityTone(str, Enum):
    INFO = 'info'
    WARN = 'warn'
    SUCCESS = 'success'


class AiActivityEvent(BaseModel):
    id: str
    role: str
    stage: str
    message: str
    tone: AiActivityTone
    timestamp: str


class StrategySignal(BaseModel):
    strategy: StrategyId
    action: SignalAction
    timeframe: str
    reason: str


class LiquidationSlice(BaseModel):
    sliceNumber: int
    targetShares: int
    actualShares: int
    status: LiquidationSliceStatus
    scheduledAt: str
    executedAt: str | None = None


class LiquidationProgress(BaseModel):
    isActive: bool
    totalSlices: int
    executedSlices: int
    totalTargetShares: int
    totalExecutedShares: int
    slices: list[LiquidationSlice]


class AiDecision(BaseModel):
    recommendedStrategy: StrategyId
    confidence: float = Field(ge=0.0, le=1.0)
    regime: str
    explanation: str


class MarketFeatures(BaseModel):
    symbol: str
    timestamp: str
    lastPrice: float
    ema20: float
    bollingerLower: float
    rsi14: float
    donchianUpper: float
    donchianLower: float
    volume: float
    volumeAverage20: float


class PolicyOutcome(BaseModel):
    accepted: bool
    reason: str
    minimumConfidence: float
    action: SignalAction


class AiDecisionLineageRecord(BaseModel):
    id: str
    strategy: StrategyId
    action: SignalAction
    confidence: float
    regime: str
    explanation: str
    thesis: str
    invalidation: str
    maxHoldingMinutes: int
    policyAccepted: bool
    policyReason: str
    modelName: str
    provider: str
    usedFallback: bool
    timestamp: str


class ExecutionIntent(BaseModel):
    id: str
    strategy: StrategyId
    action: SignalAction
    symbol: str
    shares: int
    confidence: float
    status: ExecutionIntentStatus
    policyReason: str
    thesis: str
    invalidation: str
    createdAt: str
    updatedAt: str


class BrokerAction(BaseModel):
    id: str
    intentId: str
    broker: str
    action: SignalAction
    symbol: str
    shares: int
    status: BrokerActionStatus
    fillPrice: float | None = None
    errorMessage: str | None = None
    timestamp: str


class MarketContext(BaseModel):
    volatility: MarketVolatility
    trend: MarketTrend
    volume_ratio: float
    timeframe: str


class MeanReversionInput(BaseModel):
    current_price: float
    lower_band: float
    middle_average: float
    rsi14: float


class TrendFollowingInput(BaseModel):
    close: float
    upper_donchian: float
    lower_donchian: float
    volume: float
    volume_average_20: float
    volatility: MarketVolatility
    trend: MarketTrend


class DashboardSnapshot(BaseModel):
    system: SystemStatus
    portfolio: PortfolioSnapshot
    positions: list[PositionSummary]
    trades: list[TradeRecord]
    telemetry: list[AiTelemetryEvent]
    aiActivity: list[AiActivityEvent]
    signals: list[StrategySignal]
    marketFeatures: MarketFeatures
    aiDecision: AiDecision
    policyOutcome: PolicyOutcome
    decisionLineage: list[AiDecisionLineageRecord]
    executionIntents: list[ExecutionIntent]
    brokerActions: list[BrokerAction]
    liquidation: LiquidationProgress


class StateChangeRequest(BaseModel):
    state: SystemState


class StrategyChangeRequest(BaseModel):
    strategy: StrategyId