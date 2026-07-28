import type { MeetingHistoryEntry } from '../types/contracts'

interface AgentCardState {
  agentId: string
  vote: string
  confidence: number
}

const deriveCards = (history: MeetingHistoryEntry[]): AgentCardState[] => {
  const latestByAgent = new Map<string, AgentCardState>()
  for (const entry of history) {
    if (entry.entry_type !== 'vote' || !entry.agent_id || !entry.vote) {
      continue
    }
    latestByAgent.set(entry.agent_id, {
      agentId: entry.agent_id,
      vote: entry.vote,
      confidence: Number(entry.confidence ?? 0),
    })
  }
  return [...latestByAgent.values()]
}

export const AgentCards = ({ history }: { history: MeetingHistoryEntry[] }) => {
  const cards = deriveCards(history)

  return (
    <section className="panel agent-cards">
      <header>
        <h3>Agent Votes</h3>
        <p>Current advisory vote and confidence state by agent.</p>
      </header>
      <div className="agent-grid">
        {cards.length === 0 ? (
          <p className="empty">No vote cards available yet.</p>
        ) : (
          cards.map((card) => (
            <article key={card.agentId}>
              <h4>{card.agentId.slice(0, 8)}</h4>
              <p>{card.vote}</p>
              <progress max={100} value={card.confidence} />
              <small>{card.confidence}% confidence</small>
            </article>
          ))
        )}
      </div>
    </section>
  )
}
