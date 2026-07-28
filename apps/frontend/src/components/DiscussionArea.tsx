import type { MeetingHistoryEntry } from '../types/contracts'

export const DiscussionArea = ({ history }: { history: MeetingHistoryEntry[] }) => {
  const messages = history.filter((entry) => entry.entry_type === 'message')

  return (
    <section className="panel discussion-area">
      <header>
        <h3>Discussion Area</h3>
        <p>Live and historical discussion messages from the backend timeline.</p>
      </header>
      <ul>
        {messages.length === 0 ? (
          <li className="empty">No discussion messages available yet.</li>
        ) : (
          messages.map((entry, index) => (
            <li key={`${entry.agent_id}-${index}`}>
              <small>{entry.message_type ?? 'discussion'}</small>
              <p>{entry.content}</p>
              <span>{entry.agent_id?.slice(0, 8) ?? 'system'}</span>
            </li>
          ))
        )}
      </ul>
    </section>
  )
}
