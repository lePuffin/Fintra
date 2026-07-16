import type { PortfolioSnapshot, StrategyId, SystemStatus, TradeRecord } from '@fintra/contracts';
import { computeAiRequestCost } from '@fintra/domain';
import type { PlatformRepositories } from '@fintra/interfaces';

export function createInMemoryPlatform(): PlatformRepositories {
  let systemStatus: SystemStatus = {
    currentState: 'PAUSED',
    activeStrategy: 'mean_reversion',
    environment: 'live',
    updatedAt: new Date().toISOString(),
  };

  let portfolioSnapshot: PortfolioSnapshot = {
    timestamp: new Date().toISOString(),
    equity: 102_450.25,
    grossProfit: 2_450.25,
    netProfit: 1_764.18,
    aiCostUsd: 0,
    sessionNetValue: 101_764.18,
  };

  const positions = [
    {
      symbol: 'SPY',
      side: 'LONG' as const,
      shares: 120,
      entryPrice: 615.12,
      lastPrice: 617.44,
      unrealizedPnl: 278.4,
    },
    {
      symbol: 'QQQ',
      side: 'LONG' as const,
      shares: 40,
      entryPrice: 544.33,
      lastPrice: 540.12,
      unrealizedPnl: -168.4,
    },
  ];

  const trades: TradeRecord[] = [
    {
      id: 'trade-001',
      symbol: 'SPY',
      direction: 'BUY',
      price: 615.12,
      shares: 120,
      status: 'OPEN',
      timestamp: new Date().toISOString(),
    },
    {
      id: 'trade-002',
      symbol: 'XLK',
      direction: 'SELL',
      price: 238.55,
      shares: 60,
      status: 'CLOSED',
      timestamp: new Date(Date.now() - 15 * 60_000).toISOString(),
    },
  ];

  const telemetry = [
    {
      id: 'telemetry-001',
      modelName: 'gpt-4o',
      provider: 'OpenAI',
      promptTokens: 1800,
      completionTokens: 420,
      costUsd: computeAiRequestCost('gpt-4o', 1800, 420),
      timestamp: new Date(Date.now() - 45_000).toISOString(),
    },
    {
      id: 'telemetry-002',
      modelName: 'gemini-1.5-flash',
      provider: 'Google',
      promptTokens: 2400,
      completionTokens: 540,
      costUsd: computeAiRequestCost('gemini-1.5-flash', 2400, 540),
      timestamp: new Date(Date.now() - 90_000).toISOString(),
    },
  ];

  return {
    systemStateRepository: {
      async getSystemStatus() {
        return systemStatus;
      },
      async saveSystemStatus(status) {
        systemStatus = status;
      },
    },
    portfolioRepository: {
      async getPortfolioSnapshot() {
        return portfolioSnapshot;
      },
      async savePortfolioSnapshot(snapshot) {
        portfolioSnapshot = {
          ...snapshot,
          timestamp: new Date().toISOString(),
        };
      },
    },
    positionRepository: {
      async listPositions() {
        return positions;
      },
    },
    tradeRepository: {
      async listTrades() {
        return trades;
      },
    },
    telemetryRepository: {
      async listTelemetryEvents() {
        return telemetry;
      },
      async sumTelemetryCostUsd() {
        return telemetry.reduce((total, event) => total + event.costUsd, 0);
      },
    },
    brokerGateway: {
      async validateEnvironment(environment) {
        if (environment !== 'paper' && environment !== 'live') {
          throw new Error(`Unsupported trading environment: ${environment}`);
        }
      },
      async validateStrategySelection(strategy: StrategyId) {
        if (!['mean_reversion', 'trend_following'].includes(strategy)) {
          throw new Error(`Unsupported strategy: ${strategy}`);
        }
      },
    },
  };
}