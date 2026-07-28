import type { DecisionType, MeetingHistoryEntry, VoteType } from '../types/contracts'

const voteWeight: Record<VoteType, number> = {
  strong_buy: 2,
  buy: 1,
  hold: 0,
  sell: -1,
  strong_sell: -2,
}

const decisionTone = (decisionType: DecisionType | null): string => {
  if (!decisionType) return 'Pending'
  if (decisionType === 'BUY' || decisionType === 'SHORT') return 'Aggressive'
  if (decisionType === 'SELL' || decisionType === 'COVER') return 'Defensive'
  return 'Neutral'
}

export const ConsensusBanner = ({ history }: { history: MeetingHistoryEntry[] }) => {
  const votes = history.filter((entry) => entry.entry_type === 'vote' && entry.vote)
  const decision = history.find((entry) => entry.entry_type === 'decision')

  const score = votes.reduce((total, entry) => total + voteWeight[entry.vote as VoteType], 0)
  const confidence = votes.length
    ? Math.round(
        votes.reduce((total, entry) => total + Number(entry.confidence ?? 0), 0) /
          votes.length,
      )
    : 0

  return (
    <section className="panel consensus-banner">
      <h3>Consensus Banner</h3>
      <div className="consensus-grid">
        <span>
          <strong>Advisory Score</strong>
          <em>{score}</em>
        </span>
        <span>
          <strong>Avg. Confidence</strong>
          <em>{confidence}%</em>
        </span>
        <span>
          <strong>Decision Tone</strong>
          <em>{decisionTone((decision?.decision_type ?? null) as DecisionType | null)}</em>
        </span>
      </div>
    </section>
  )
}
