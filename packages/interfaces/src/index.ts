import type {
  AiTelemetryEvent,
  PortfolioSnapshot,
  PositionSummary,
  StrategyId,
  SystemStatus,
  TradeRecord,
} from '@fintra/contracts';

export interface SystemStateRepository {
  getSystemStatus(): Promise<SystemStatus>;
  saveSystemStatus(status: SystemStatus): Promise<void>;
}

export interface PortfolioRepository {
  getPortfolioSnapshot(): Promise<PortfolioSnapshot>;
  savePortfolioSnapshot(snapshot: PortfolioSnapshot): Promise<void>;
}

export interface PositionRepository {
  listPositions(): Promise<PositionSummary[]>;
}

export interface TradeRepository {
  listTrades(): Promise<TradeRecord[]>;
}

export interface TelemetryRepository {
  listTelemetryEvents(): Promise<AiTelemetryEvent[]>;
  sumTelemetryCostUsd(): Promise<number>;
}

export interface BrokerGateway {
  validateEnvironment(environment: SystemStatus['environment']): Promise<void>;
  validateStrategySelection(strategy: StrategyId): Promise<void>;
}

export interface PlatformRepositories {
  systemStateRepository: SystemStateRepository;
  portfolioRepository: PortfolioRepository;
  positionRepository: PositionRepository;
  tradeRepository: TradeRepository;
  telemetryRepository: TelemetryRepository;
  brokerGateway: BrokerGateway;
}