import { useEffect, useMemo, useRef, useState } from 'react';

import type { DashboardSnapshot, StrategyId, SystemState } from '@fintra/contracts';

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:4000';

async function requestJson<T>(input: string, init?: RequestInit, timeoutMs = 9000): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(input, {
      ...init,
      signal: controller.signal,
    });

    if (!response.ok) {
      let detail = response.statusText;
      try {
        const payload = (await response.json()) as { detail?: string };
        if (payload.detail) {
          detail = payload.detail;
        }
      } catch {
        // Keep generic status text when JSON parsing fails.
      }
      throw new Error(detail || 'Request failed');
    }

    return (await response.json()) as T;
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('Request timed out. Please try again.');
    }
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }
}

async function readDashboard(): Promise<DashboardSnapshot> {
  return requestJson<DashboardSnapshot>(`${apiBaseUrl}/api/dashboard`, undefined, 7000);
}

async function changeSystemState(state: SystemState): Promise<DashboardSnapshot> {
  return requestJson<DashboardSnapshot>(`${apiBaseUrl}/api/system/state`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ state }),
  });
}

async function changeStrategy(strategy: StrategyId): Promise<DashboardSnapshot> {
  return requestJson<DashboardSnapshot>(`${apiBaseUrl}/api/system/strategy`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ strategy }),
  });
}

function money(value: number): string {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 2,
  }).format(value);
}

function toDisplayState(state: SystemState | undefined): 'Running' | 'Stopping' | 'Paused' | 'Ready' {
  if (state === 'RUNNING') {
    return 'Running';
  }
  if (state === 'STOPPING') {
    return 'Stopping';
  }
  if (state === 'PAUSED') {
    return 'Paused';
  }
  return 'Ready';
}

function toStateClass(state: SystemState | undefined): 'running' | 'stopping' | 'paused' | 'ready' {
  if (state === 'RUNNING') {
    return 'running';
  }
  if (state === 'STOPPING') {
    return 'stopping';
  }
  if (state === 'PAUSED') {
    return 'paused';
  }
  return 'ready';
}

function toOperationalBallClass(state: SystemState | undefined): 'live' | 'faulty' | 'not-operational' {
  if (state === 'RUNNING') {
    return 'live';
  }
  if (state === 'PAUSED') {
    return 'faulty';
  }
  return 'not-operational';
}

export function App() {
  const [snapshot, setSnapshot] = useState<DashboardSnapshot | null>(null);
  const [pending, setPending] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [tradesPage, setTradesPage] = useState(1);
  const [positionsPage, setPositionsPage] = useState(1);
  const [portfolioHistory, setPortfolioHistory] = useState<
    Array<{ timestamp: string; equity: number; netProfit: number }>
  >([]);
  const latestSnapshotRef = useRef<DashboardSnapshot | null>(null);
  const streamEndRef = useRef<HTMLLIElement | null>(null);
  const pageSize = 5;

  const refreshMs = snapshot?.system.currentState === 'RUNNING' ? 1000 : 5000;

  useEffect(() => {
    let active = true;

    const applySnapshot = (nextSnapshot: DashboardSnapshot) => {
      const current = latestSnapshotRef.current;
      if (current && !isSnapshotNewerOrEqual(nextSnapshot, current)) {
        return;
      }

      latestSnapshotRef.current = nextSnapshot;
      setSnapshot(nextSnapshot);
      setErrorMessage(null);
      setPortfolioHistory((previous) => {
        const nextPoint = {
          timestamp: nextSnapshot.portfolio.timestamp,
          equity: nextSnapshot.portfolio.equity,
          netProfit: nextSnapshot.portfolio.netProfit,
        };

        if (previous.at(-1)?.timestamp === nextPoint.timestamp) {
          return previous;
        }

        return [...previous, nextPoint].slice(-40);
      });
    };

    const load = async () => {
      try {
        const nextSnapshot = await readDashboard();
        if (active) {
          applySnapshot(nextSnapshot);
        }
      } catch (error) {
        if (active) {
          setErrorMessage(error instanceof Error ? error.message : 'Unknown dashboard error');
        }
      }
    };

    void load();
    const timer = window.setInterval(() => {
      void load();
    }, refreshMs);

    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [refreshMs]);

  const positionSeries = useMemo(() => {
    const labels: string[] = [];
    const opened: number[] = [];
    const closed: number[] = [];

    const orderedTrades = [...(snapshot?.trades ?? [])].sort((a, b) =>
      a.timestamp.localeCompare(b.timestamp),
    );

    let openCount = 0;
    let closedCount = 0;
    for (const trade of orderedTrades) {
      if (trade.status === 'OPEN') {
        openCount += 1;
      }

      if (trade.status === 'CLOSED') {
        closedCount += 1;
      }

      labels.push(formatTime(trade.timestamp));
      opened.push(openCount);
      closed.push(closedCount);
    }

    return {
      labels,
      series: [
        { label: 'Opened Positions', color: '#66d9b7', data: opened },
        { label: 'Closed Positions', color: '#fcbf49', data: closed },
      ],
    };
  }, [snapshot?.trades]);

  const pagedPositions = useMemo(() => {
    const positions = snapshot?.positions ?? [];
    const totalPages = Math.max(1, Math.ceil(positions.length / pageSize));
    const safePage = Math.min(Math.max(positionsPage, 1), totalPages);
    const start = (safePage - 1) * pageSize;
    return {
      items: positions.slice(start, start + pageSize),
      page: safePage,
      totalPages,
      total: positions.length,
    };
  }, [positionsPage, snapshot?.positions]);

  const pagedTrades = useMemo(() => {
    const trades = snapshot?.trades ?? [];
    const totalPages = Math.max(1, Math.ceil(trades.length / pageSize));
    const safePage = Math.min(Math.max(tradesPage, 1), totalPages);
    const start = (safePage - 1) * pageSize;
    return {
      items: trades.slice(start, start + pageSize),
      page: safePage,
      totalPages,
      total: trades.length,
    };
  }, [tradesPage, snapshot?.trades]);

  const portfolioSeries = useMemo(() => {
    return {
      labels: portfolioHistory.map((point) => formatTime(point.timestamp)),
      series: [
        {
          label: 'Balance',
          color: '#66d9b7',
          data: portfolioHistory.map((point) => point.equity),
        },
        {
          label: 'Profit (Post-Tax)',
          color: '#fcbf49',
          data: portfolioHistory.map((point) => point.netProfit),
        },
      ],
    };
  }, [portfolioHistory]);

  const aggregatedTelemetry = useMemo(() => {
    const grouped = new Map<string, { modelName: string; provider: string; tokens: number; costUsd: number }>();

    for (const event of snapshot?.telemetry ?? []) {
      const key = `${event.modelName}::${event.provider}`;
      const previous = grouped.get(key);
      if (previous) {
        previous.tokens += event.promptTokens + event.completionTokens;
        previous.costUsd += event.costUsd;
      } else {
        grouped.set(key, {
          modelName: event.modelName,
          provider: event.provider,
          tokens: event.promptTokens + event.completionTokens,
          costUsd: event.costUsd,
        });
      }
    }

    return [...grouped.values()].sort((left, right) => right.costUsd - left.costUsd);
  }, [snapshot?.telemetry]);

  useEffect(() => {
    setTradesPage(1);
  }, [snapshot?.trades.length]);

  useEffect(() => {
    setPositionsPage(1);
  }, [snapshot?.positions.length]);

  const aiActivityStream = useMemo(
    () =>
      [...(snapshot?.aiActivity ?? [])]
        .sort((left, right) => left.timestamp.localeCompare(right.timestamp))
        .slice(-24),
    [snapshot?.aiActivity],
  );

  const systemState = snapshot?.system.currentState;
  const displayState = toDisplayState(systemState);
  const isReadyState = displayState === 'Ready';

  useEffect(() => {
    if (!streamEndRef.current) {
      return;
    }
    streamEndRef.current.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [aiActivityStream]);

  const handleStateChange = async (state: SystemState) => {
    setPending(true);
    try {
      const nextSnapshot = await changeSystemState(state);
      if (!latestSnapshotRef.current || isSnapshotNewerOrEqual(nextSnapshot, latestSnapshotRef.current)) {
        latestSnapshotRef.current = nextSnapshot;
        setSnapshot(nextSnapshot);
        setErrorMessage(null);
      }
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : 'Unknown command error');
    } finally {
      setPending(false);
    }
  };

  const handleStrategyChange = async (strategy: StrategyId) => {
    setPending(true);
    try {
      const nextSnapshot = await changeStrategy(strategy);
      if (!latestSnapshotRef.current || isSnapshotNewerOrEqual(nextSnapshot, latestSnapshotRef.current)) {
        latestSnapshotRef.current = nextSnapshot;
        setSnapshot(nextSnapshot);
        setErrorMessage(null);
      }
    } catch (error) {
      setErrorMessage(error instanceof Error ? error.message : 'Unknown command error');
    } finally {
      setPending(false);
    }
  };

  return (
    <main className="shell">
      <section className="hero">
        <div className="hero-title">
          <h1>Fintra</h1>
        </div>
        <div className="hero-metrics">
          <MetricChip label="Equity" value={money(snapshot?.portfolio.equity ?? 0)} />
          <MetricChip label="Gross P&L" value={money(snapshot?.portfolio.grossProfit ?? 0)} />
          <MetricChip label="Net P&L" value={money(snapshot?.portfolio.netProfit ?? 0)} />
          <MetricChip label="Session Net Value" value={money(snapshot?.portfolio.sessionNetValue ?? 0)} />
        </div>
      </section>

      {errorMessage ? <section className="banner error">{errorMessage}</section> : null}

      <section className="grid content-grid">
        <div className="panel">
          <div className="panel-header">
            <h2 className="control-title">
              <span
                className={`state-ball state-ball-${toOperationalBallClass(snapshot?.system.currentState)}`}
                title={`System status: ${toDisplayState(snapshot?.system.currentState)}`}
                aria-label={`System status ${toDisplayState(snapshot?.system.currentState)}`}
              />
              Trading Controls
            </h2>
            <span className={`control-state control-state-${toStateClass(snapshot?.system.currentState)}`}>
              {toDisplayState(snapshot?.system.currentState)}
            </span>
          </div>

          <div className="button-row control-row">
            <button
              className={`control-btn ${snapshot?.system.currentState === 'RUNNING' ? 'control-btn-running' : ''}`}
              disabled={pending || (systemState !== 'OFF' && systemState !== 'PAUSED')}
              onClick={() => void handleStateChange('RUNNING')}
            >
              Start
            </button>
            <button
              className={`control-btn ${snapshot?.system.currentState === 'PAUSED' ? 'control-btn-paused' : ''}`}
              disabled={pending || systemState !== 'RUNNING'}
              onClick={() => void handleStateChange('PAUSED')}
            >
              Pause
            </button>
            <button
              className={`control-btn ${snapshot?.system.currentState === 'STOPPING' ? 'control-btn-stopping' : ''}`}
              disabled={pending || systemState !== 'RUNNING'}
              onClick={() => void handleStateChange('STOPPING')}
            >
              Stop
            </button>
          </div>

          <div className="strategy-dropdown">
            <label htmlFor="strategy-select">Strategy</label>
            <select
              id="strategy-select"
              value={snapshot?.system.activeStrategy ?? 'mean_reversion'}
              disabled={pending}
              onChange={(event) => void handleStrategyChange(event.target.value as StrategyId)}
            >
              <option value="mean_reversion">Mean Reversion</option>
              <option value="trend_following">Trend Following</option>
            </select>
          </div>

          <div className="ai-log-box" aria-live="polite">
            <div className="ai-log-header">
              <h3>AI Activity Stream</h3>
              <span>{isReadyState ? 'Team Idle' : 'Live Inference'}</span>
            </div>
            {aiActivityStream.length === 0 ? (
              <p className="muted">Waiting for the AI team conversation...</p>
            ) : (
              <ul className="ai-log-list">
                {aiActivityStream.map((entry) => (
                  <li key={entry.id} className={`ai-chat-line tone-${entry.tone}`}>
                    <div className="ai-chat-meta">
                      <span className={`ai-role role-${entry.role.replaceAll('_', '-')}`}>{formatRole(entry.role)}</span>
                      <span>{formatTime(entry.timestamp)}</span>
                    </div>
                    <strong>{entry.message}</strong>
                  </li>
                ))}
                <li ref={streamEndRef} className="ai-stream-anchor" aria-hidden="true" />
              </ul>
            )}
          </div>
        </div>

        <div className="panel">
          <div className="panel-header">
            <h2>Execution, Positions and Trades</h2>
            <span>{snapshot?.positions.length ?? 0} open</span>
          </div>

          <div className="subsection">
            <div className="subsection-header">
              <h3>STOPPING Execution</h3>
              <span>
                {snapshot?.liquidation.executedSlices ?? 0}/{snapshot?.liquidation.totalSlices ?? 0}
              </span>
            </div>
            <ul className="event-list liquidation-list compact-list">
              {(snapshot?.liquidation.slices ?? []).map((slice) => (
                <li key={slice.sliceNumber}>
                  <strong>{slice.status === 'EXECUTED' ? 'Order Executed' : 'Pending Close Order'}</strong>
                  <span>{slice.status}</span>
                  <span>
                    Target {slice.targetShares} • Closed {slice.actualShares}
                  </span>
                  <span>
                    {slice.executedAt
                      ? `Executed at ${formatTime(slice.executedAt)}`
                      : `Scheduled ${formatTime(slice.scheduledAt)}`}
                  </span>
                </li>
              ))}
            </ul>
          </div>

          <div className="subsection">
            <div className="subsection-header">
              <h3>Open Positions</h3>
              <span>
                {pagedPositions.total} total • page {pagedPositions.page}/{pagedPositions.totalPages}
              </span>
            </div>
            <div className="table-shell">
              <table>
                <thead>
                  <tr>
                    <th>Symbol</th>
                    <th>Side</th>
                    <th>Qty</th>
                    <th>Entry</th>
                    <th>Last</th>
                    <th>Unrealized</th>
                  </tr>
                </thead>
                <tbody>
                  {pagedPositions.items.map((position) => (
                    <tr key={position.symbol}>
                      <td>{position.symbol}</td>
                      <td>{position.side}</td>
                      <td>{position.shares}</td>
                      <td>{money(position.entryPrice)}</td>
                      <td>{money(position.lastPrice)}</td>
                      <td>{money(position.unrealizedPnl)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="pager-row">
              <button
                className="pager-btn"
                disabled={pending || pagedPositions.page <= 1}
                onClick={() => setPositionsPage((page) => Math.max(1, page - 1))}
              >
                Previous
              </button>
              <button
                className="pager-btn"
                disabled={pending || pagedPositions.page >= pagedPositions.totalPages}
                onClick={() =>
                  setPositionsPage((page) => Math.min(pagedPositions.totalPages, page + 1))
                }
              >
                Next
              </button>
            </div>
          </div>

          <div className="subsection">
            <div className="subsection-header">
              <h3>Recent Trades</h3>
              <span>
                {pagedTrades.total} total • page {pagedTrades.page}/{pagedTrades.totalPages}
              </span>
            </div>
            <ul className="event-list trades compact-list">
              {pagedTrades.items.map((trade) => (
                <li key={trade.id}>
                  <strong>{trade.symbol}</strong>
                  <span>{trade.direction}</span>
                  <span>{trade.status}</span>
                  <span>{money(trade.price)}</span>
                </li>
              ))}
            </ul>
            <div className="pager-row">
              <button
                className="pager-btn"
                disabled={pending || pagedTrades.page <= 1}
                onClick={() => setTradesPage((page) => Math.max(1, page - 1))}
              >
                Previous
              </button>
              <button
                className="pager-btn"
                disabled={pending || pagedTrades.page >= pagedTrades.totalPages}
                onClick={() => setTradesPage((page) => Math.min(pagedTrades.totalPages, page + 1))}
              >
                Next
              </button>
            </div>
          </div>
        </div>

        <div className="panel">
          <div className="panel-header">
            <h2>Positions Over Time</h2>
            <span>{snapshot?.trades.length ?? 0} events</span>
          </div>
          <LineChart
            labels={positionSeries.labels}
            series={positionSeries.series}
            yFormatter={(value) => String(Math.round(value))}
            emptyText="Position history will appear as trades are recorded."
          />
        </div>

        <div className="panel">
          <div className="panel-header">
            <h2>Balance and Profit Over Time</h2>
            <span>{portfolioHistory.length} samples</span>
          </div>
          <LineChart
            labels={portfolioSeries.labels}
            series={portfolioSeries.series}
            yFormatter={(value) => money(value)}
            emptyText="Portfolio timeline builds while the session runs."
          />
        </div>

        <div className="panel">
          <div className="panel-header">
            <h2>Market Features</h2>
            <span>{snapshot?.marketFeatures.symbol ?? 'N/A'}</span>
          </div>
          <div className="insight-grid">
            <div>
              <p className="muted">Last Price</p>
              <strong>{money(snapshot?.marketFeatures.lastPrice ?? 0)}</strong>
            </div>
            <div>
              <p className="muted">EMA20</p>
              <strong>{money(snapshot?.marketFeatures.ema20 ?? 0)}</strong>
            </div>
            <div>
              <p className="muted">RSI14</p>
              <strong>{(snapshot?.marketFeatures.rsi14 ?? 0).toFixed(1)}</strong>
            </div>
            <div>
              <p className="muted">Volume Ratio</p>
              <strong>
                {snapshot
                  ? (snapshot.marketFeatures.volume / Math.max(1, snapshot.marketFeatures.volumeAverage20)).toFixed(2)
                  : '0.00'}
              </strong>
            </div>
          </div>
        </div>

        <div className="panel">
          <div className="panel-header">
            <h2>Inference Lineage and Execution</h2>
            <span>{snapshot?.decisionLineage.length ?? 0} decisions</span>
          </div>
          <ul className="event-list trades compact-list">
            {(snapshot?.decisionLineage ?? []).slice(0, 5).map((decision) => (
              <li key={decision.id}>
                <strong>{decision.strategy}</strong>
                <span>{decision.action}</span>
                <span>{Math.round(decision.confidence * 100)}%</span>
                <span>{decision.policyAccepted ? 'ACCEPTED' : 'BLOCKED'}</span>
              </li>
            ))}
          </ul>

          <div className="table-shell">
            <table>
              <thead>
                <tr>
                  <th>Intent</th>
                  <th>Action</th>
                  <th>Symbol</th>
                  <th>Shares</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {(snapshot?.executionIntents ?? []).slice(0, 5).map((intent) => (
                  <tr key={intent.id}>
                    <td>{intent.strategy}</td>
                    <td>{intent.action}</td>
                    <td>{intent.symbol}</td>
                    <td>{intent.shares}</td>
                    <td>{intent.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="table-shell">
            <table>
              <thead>
                <tr>
                  <th>Broker</th>
                  <th>Action</th>
                  <th>Symbol</th>
                  <th>Shares</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {(snapshot?.brokerActions ?? []).slice(0, 5).map((action) => (
                  <tr key={action.id}>
                    <td>{action.broker}</td>
                    <td>{action.action}</td>
                    <td>{action.symbol}</td>
                    <td>{action.shares}</td>
                    <td>{action.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <footer className="footer">
        <div className="panel footer-panel">
          <div className="panel-header">
            <h2>AI Router and Cost Bundle</h2>
            <span>Updated Net Value: {money(snapshot?.portfolio.sessionNetValue ?? 0)}</span>
          </div>
          <div className="insight-grid">
            <div>
              <p className="muted">Recommended Strategy</p>
              <strong>{snapshot?.aiDecision.recommendedStrategy ?? 'unavailable'}</strong>
            </div>
            <div>
              <p className="muted">Recommended Action</p>
              <strong>{snapshot?.policyOutcome.action ?? 'HOLD'}</strong>
            </div>
            <div>
              <p className="muted">Detected Regime</p>
              <strong>{snapshot?.aiDecision.regime ?? 'unavailable'}</strong>
            </div>
            <div>
              <p className="muted">Policy</p>
              <strong>{snapshot?.policyOutcome.accepted ? 'Approved' : 'Blocked'}</strong>
            </div>
          </div>
          <p className="muted">
            Confidence: {Math.round((snapshot?.aiDecision.confidence ?? 0) * 100)}% (higher means
            stronger match between current market regime and the recommended strategy).
          </p>
          <p className="muted">Policy reason: {snapshot?.policyOutcome.reason ?? 'unavailable'}</p>

          <div className="table-shell">
            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Owner</th>
                  <th>Tokens</th>
                  <th>Cost</th>
                </tr>
              </thead>
              <tbody>
                {aggregatedTelemetry.map((event) => (
                  <tr key={`${event.modelName}-${event.provider}`}>
                    <td>{event.modelName}</td>
                    <td>{event.provider}</td>
                    <td>{event.tokens}</td>
                    <td>{money(event.costUsd)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="footer-note">
            Copyright TheCPuffin - {new Date().toLocaleDateString()}
          </p>
        </div>
      </footer>
    </main>
  );
}

function MetricChip({ label, value }: { label: string; value: string }) {
  return (
    <article className="metric-chip">
      <p>{label}</p>
      <strong>{value}</strong>
    </article>
  );
}

function formatTime(timestamp: string): string {
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function formatRole(role: string): string {
  return role
    .split('_')
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(' ');
}

function snapshotMoment(snapshot: DashboardSnapshot): number {
  const moments = [Date.parse(snapshot.system.updatedAt), Date.parse(snapshot.portfolio.timestamp)].filter(
    (value) => Number.isFinite(value),
  );
  if (moments.length === 0) {
    return Number.NEGATIVE_INFINITY;
  }
  return Math.max(...moments);
}

function isSnapshotNewerOrEqual(nextSnapshot: DashboardSnapshot, currentSnapshot: DashboardSnapshot): boolean {
  return snapshotMoment(nextSnapshot) >= snapshotMoment(currentSnapshot);
}

function LineChart({
  labels,
  series,
  yFormatter,
  emptyText,
}: {
  labels: string[];
  series: Array<{ label: string; color: string; data: number[] }>;
  yFormatter: (value: number) => string;
  emptyText: string;
}) {
  const allValues = series.flatMap((item) => item.data);
  if (labels.length < 2 || allValues.length < 2) {
    return <p className="muted">{emptyText}</p>;
  }

  const min = Math.min(...allValues);
  const max = Math.max(...allValues);
  const range = max - min || 1;
  const maxLength = Math.max(...series.map((item) => item.data.length));
  const mid = min + range / 2;
  const midLabelIndex = Math.floor((labels.length - 1) / 2);

  const getY = (value: number) => {
    return 100 - ((value - min) / range) * 100;
  };

  return (
    <div className="line-chart">
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="timeline chart">
        {series.map((item) => {
          const points = item.data
            .map((value, index) => {
              const x = maxLength > 1 ? (index / (maxLength - 1)) * 100 : 0;
              return `${x},${getY(value)}`;
            })
            .join(' ');

          return (
            <polyline
              key={item.label}
              fill="none"
              stroke={item.color}
              strokeWidth="1.4"
              points={points}
            />
          );
        })}
      </svg>

      <div className="chart-axis-y">
        <span>{yFormatter(max)}</span>
        <span>{yFormatter(mid)}</span>
        <span>{yFormatter(min)}</span>
      </div>

      <div className="chart-legend">
        {series.map((item) => (
          <span key={item.label}>
            <i style={{ backgroundColor: item.color }} />
            {item.label}
          </span>
        ))}
      </div>

      <div className="chart-axis chart-axis-x">
        <span>{labels[0]}</span>
        <span>{labels[midLabelIndex]}</span>
        <span>{labels.at(-1)}</span>
      </div>
    </div>
  );
}