import type {
  LiquidationSlice,
  MeanReversionInput,
  StrategyId,
  StrategySignal,
  SystemState,
  TrendFollowingInput,
} from '@fintra/contracts';

const transitions: Record<SystemState, readonly SystemState[]> = {
  OFF: ['RUNNING'],
  RUNNING: ['PAUSED', 'STOPPING', 'OFF'],
  PAUSED: ['RUNNING', 'STOPPING', 'OFF'],
  STOPPING: ['OFF'],
};

const modelRates = {
  'gemini-1.5-flash': {
    inputPerToken: 0.075 / 1_000_000,
    outputPerToken: 0.3 / 1_000_000,
  },
  'gpt-4o': {
    inputPerToken: 2.5 / 1_000_000,
    outputPerToken: 10 / 1_000_000,
  },
} as const;

export function assertValidStateTransition(currentState: SystemState, nextState: SystemState): void {
  if (currentState === nextState) {
    return;
  }

  if (!transitions[currentState].includes(nextState)) {
    throw new Error(`Invalid state transition from ${currentState} to ${nextState}`);
  }
}

export function assertKnownStrategy(strategy: StrategyId): void {
  if (!['mean_reversion', 'trend_following'].includes(strategy)) {
    throw new Error(`Unknown strategy: ${strategy}`);
  }
}

export function computePortugueseNetProfit(grossProfit: number): number {
  if (grossProfit <= 0) {
    return grossProfit;
  }

  return grossProfit * (1 - 0.28);
}

export function computeAiRequestCost(modelName: keyof typeof modelRates, promptTokens: number, completionTokens: number): number {
  const rate = modelRates[modelName];
  return promptTokens * rate.inputPerToken + completionTokens * rate.outputPerToken;
}

export function computeSessionNetValue(initialCapital: number, netProfit: number, totalAiCostUsd: number): number {
  return initialCapital + netProfit - totalAiCostUsd;
}

export function evaluateMeanReversionSignal(input: MeanReversionInput): StrategySignal {
  const oversoldBreak = input.currentPrice < input.lowerBand && input.rsi14 < 30;
  if (oversoldBreak) {
    return {
      action: 'BUY',
      reason: `Price broke below lower band with RSI ${input.rsi14.toFixed(1)}; target mean ${input.middleAverage.toFixed(2)}`,
    };
  }

  return {
    action: 'HOLD',
    reason: 'No oversold mean-reversion setup is active',
  };
}

export function evaluateTrendFollowingSignal(input: TrendFollowingInput): StrategySignal {
  const highMomentum = input.volatility === 'HIGH' && input.trend === 'STRONG';
  const strongVolume = input.volume >= input.volumeAverage20 * 1.5;

  if (highMomentum && strongVolume && input.close > input.upperDonchian) {
    return {
      action: 'BUY',
      reason: 'High-volatility breakout above Donchian channel with institutional volume',
    };
  }

  if (strongVolume && input.close < input.lowerDonchian) {
    return {
      action: 'SELL',
      reason: 'Breakdown below Donchian channel with strong confirmation volume',
    };
  }

  return {
    action: 'HOLD',
    reason: 'No validated trend-following breakout is active',
  };
}

export function scheduleOrderlyLiquidation(totalShares: number, slices = 5, windowMinutes = 15): LiquidationSlice[] {
  if (totalShares <= 0) {
    return [];
  }

  const baseShares = Math.floor(totalShares / slices);
  const remainder = totalShares % slices;
  const interval = Math.floor(windowMinutes / slices);

  return Array.from({ length: slices }, (_, index) => ({
    orderIndex: index + 1,
    scheduledAtMinute: index * interval,
    shares: baseShares + (index < remainder ? 1 : 0),
  })).filter((slice) => slice.shares > 0);
}