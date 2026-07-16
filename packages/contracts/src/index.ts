export type SystemState = 'RUNNING' | 'PAUSED' | 'STOPPING' | 'OFF';
export type StrategyId = 'mean_reversion' | 'trend_following';
export type TradingEnvironment = 'paper' | 'live';
export type TradeDirection = 'BUY' | 'SELL';
export type TradeStatus = 'OPEN' | 'CLOSED';
export type PositionSide = 'LONG' | 'SHORT';

export interface SystemStatus {
  currentState: SystemState;
  activeStrategy: StrategyId;
  environment: TradingEnvironment;
  updatedAt: string;
}

export interface PortfolioSnapshot {
  timestamp: string;
  equity: number;
  grossProfit: number;
  netProfit: number;
  aiCostUsd: number;
  sessionNetValue: number;
}

export interface PositionSummary {
  symbol: string;
  side: PositionSide;
  shares: number;
  entryPrice: number;
  lastPrice: number;
  unrealizedPnl: number;
}

export interface TradeRecord {
  id: string;
  symbol: string;
  direction: TradeDirection;
  price: number;
  shares: number;
  status: TradeStatus;
  timestamp: string;
}

export interface AiTelemetryEvent {
  id: string;
  modelName: string;
  provider: string;
  promptTokens: number;
  completionTokens: number;
  costUsd: number;
  timestamp: string;
}

export type AiActivityTone = 'info' | 'warn' | 'success';

export interface AiActivityEvent {
  id: string;
  role: string;
  stage: string;
  message: string;
  tone: AiActivityTone;
  timestamp: string;
}

export interface DashboardSnapshot {
  system: SystemStatus;
  portfolio: PortfolioSnapshot;
  positions: PositionSummary[];
  trades: TradeRecord[];
  telemetry: AiTelemetryEvent[];
  aiActivity: AiActivityEvent[];
  signals: StrategyInsight[];
  marketFeatures: MarketFeatures;
  aiDecision: AiDecision;
  policyOutcome: PolicyOutcome;
  decisionLineage: AiDecisionLineageRecord[];
  executionIntents: ExecutionIntent[];
  brokerActions: BrokerAction[];
  liquidation: LiquidationProgress;
}

export interface MarketFeatures {
  symbol: string;
  timestamp: string;
  lastPrice: number;
  ema20: number;
  bollingerLower: number;
  rsi14: number;
  donchianUpper: number;
  donchianLower: number;
  volume: number;
  volumeAverage20: number;
}

export interface MeanReversionInput {
  currentPrice: number;
  lowerBand: number;
  middleAverage: number;
  rsi14: number;
}

export interface TrendFollowingInput {
  close: number;
  upperDonchian: number;
  lowerDonchian: number;
  volume: number;
  volumeAverage20: number;
  volatility: 'LOW' | 'HIGH';
  trend: 'SIDEWAYS' | 'STRONG';
}

export interface StrategySignal {
  action: 'BUY' | 'SELL' | 'HOLD';
  reason: string;
}

export interface StrategyInsight extends StrategySignal {
  strategy: StrategyId;
  timeframe: string;
}

export interface AiDecision {
  recommendedStrategy: StrategyId;
  confidence: number;
  regime: string;
  explanation: string;
}

export interface PolicyOutcome {
  accepted: boolean;
  reason: string;
  minimumConfidence: number;
  action: 'BUY' | 'SELL' | 'HOLD';
}

export interface AiDecisionLineageRecord {
  id: string;
  strategy: StrategyId;
  action: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  regime: string;
  explanation: string;
  thesis: string;
  invalidation: string;
  maxHoldingMinutes: number;
  policyAccepted: boolean;
  policyReason: string;
  modelName: string;
  provider: string;
  usedFallback: boolean;
  timestamp: string;
}

export type ExecutionIntentStatus = 'PENDING' | 'SENT' | 'FILLED' | 'REJECTED' | 'SKIPPED';

export interface ExecutionIntent {
  id: string;
  strategy: StrategyId;
  action: 'BUY' | 'SELL' | 'HOLD';
  symbol: string;
  shares: number;
  confidence: number;
  status: ExecutionIntentStatus;
  policyReason: string;
  thesis: string;
  invalidation: string;
  createdAt: string;
  updatedAt: string;
}

export type BrokerActionStatus = 'SUBMITTED' | 'FILLED' | 'REJECTED';

export interface BrokerAction {
  id: string;
  intentId: string;
  broker: string;
  action: 'BUY' | 'SELL' | 'HOLD';
  symbol: string;
  shares: number;
  status: BrokerActionStatus;
  fillPrice?: number | null;
  errorMessage?: string | null;
  timestamp: string;
}

export interface LiquidationSlice {
  sliceNumber: number;
  targetShares: number;
  actualShares: number;
  status: 'PENDING' | 'EXECUTED';
  scheduledAt: string;
  executedAt?: string | null;
}

export interface LiquidationProgress {
  isActive: boolean;
  totalSlices: number;
  executedSlices: number;
  totalTargetShares: number;
  totalExecutedShares: number;
  slices: LiquidationSlice[];
}