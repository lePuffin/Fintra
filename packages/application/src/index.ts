import type { DashboardSnapshot, StrategyId, SystemState } from '@fintra/contracts';
import { assertKnownStrategy, assertValidStateTransition, computePortugueseNetProfit, computeSessionNetValue } from '@fintra/domain';
import type { PlatformRepositories } from '@fintra/interfaces';

export function createTradingApplication(platform: PlatformRepositories) {
  return {
    async getDashboardSnapshot(): Promise<DashboardSnapshot> {
      const [system, portfolio, positions, trades, telemetry, totalAiCostUsd] = await Promise.all([
        platform.systemStateRepository.getSystemStatus(),
        platform.portfolioRepository.getPortfolioSnapshot(),
        platform.positionRepository.listPositions(),
        platform.tradeRepository.listTrades(),
        platform.telemetryRepository.listTelemetryEvents(),
        platform.telemetryRepository.sumTelemetryCostUsd(),
      ]);

      const netProfit = computePortugueseNetProfit(portfolio.grossProfit);
      const sessionNetValue = computeSessionNetValue(portfolio.equity - portfolio.grossProfit, netProfit, totalAiCostUsd);

      const refreshedPortfolio = {
        ...portfolio,
        netProfit,
        aiCostUsd: totalAiCostUsd,
        sessionNetValue,
      };

      await platform.portfolioRepository.savePortfolioSnapshot(refreshedPortfolio);

      return {
        system,
        portfolio: refreshedPortfolio,
        positions,
        trades,
        telemetry,
      };
    },

    async changeSystemState(nextState: SystemState): Promise<DashboardSnapshot> {
      const current = await platform.systemStateRepository.getSystemStatus();
      await platform.brokerGateway.validateEnvironment(current.environment);
      assertValidStateTransition(current.currentState, nextState);

      await platform.systemStateRepository.saveSystemStatus({
        ...current,
        currentState: nextState,
        updatedAt: new Date().toISOString(),
      });

      return this.getDashboardSnapshot();
    },

    async changeActiveStrategy(strategy: StrategyId): Promise<DashboardSnapshot> {
      assertKnownStrategy(strategy);

      const current = await platform.systemStateRepository.getSystemStatus();
      await platform.brokerGateway.validateStrategySelection(strategy);

      await platform.systemStateRepository.saveSystemStatus({
        ...current,
        activeStrategy: strategy,
        updatedAt: new Date().toISOString(),
      });

      return this.getDashboardSnapshot();
    },
  };
}