import type { RuntimeState } from '../state/model'

export const PortfolioView = ({ state }: { state: RuntimeState }) => {
  const selectedMeeting = state.meetings.find((meeting) => meeting.id === state.selectedMeetingId)
  const portfolioId = selectedMeeting?.portfolio_id ?? null
  const positions = portfolioId ? state.positionsByPortfolio[portfolioId] ?? [] : []
  const exposure = portfolioId ? state.exposureByPortfolio[portfolioId] : null

  return (
    <section className="portfolio-view">
      <article className="panel">
        <h2>Thesis-First Portfolio</h2>
        <p>
          {portfolioId
            ? `Portfolio ${portfolioId.slice(0, 8)} positions grouped by thesis linkage.`
            : 'Select a meeting to inspect portfolio state.'}
        </p>

        <ul>
          {positions.length === 0 ? (
            <li className="empty">No portfolio positions loaded.</li>
          ) : (
            positions.map((position) => (
              <li key={position.id}>
                <strong>{position.direction}</strong>
                <span>Status: {position.status}</span>
                <small>Thesis {position.thesis_id.slice(0, 8)}</small>
              </li>
            ))
          )}
        </ul>
      </article>

      <article className="panel">
        <h2>Exposure Snapshot</h2>
        <div className="metric-grid">
          <span>
            <strong>Open</strong>
            <em>{exposure?.open_positions ?? 0}</em>
          </span>
          <span>
            <strong>Short</strong>
            <em>{exposure?.short_positions ?? 0}</em>
          </span>
          <span>
            <strong>Total</strong>
            <em>{exposure?.total_positions ?? 0}</em>
          </span>
        </div>
      </article>
    </section>
  )
}
