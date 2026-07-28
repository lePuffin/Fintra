import type { WebSocketEventDTO } from '../types/contracts'

const classify = (eventName: string): string => {
  if (eventName.includes('Tool')) return 'tool'
  if (eventName.includes('Research') || eventName.includes('Fact') || eventName.includes('Lead'))
    return 'research'
  if (eventName.includes('Order') || eventName.includes('Broker')) return 'broker'
  if (eventName.includes('Meeting') || eventName.includes('Vote')) return 'meeting'
  return 'memory'
}

export const ActivityStream = ({ events }: { events: WebSocketEventDTO[] }) => {
  return (
    <section className="panel activity-stream">
      <header>
        <h3>Activity Stream</h3>
        <p>Tools, broker, and operator-relevant activity from realtime events.</p>
      </header>
      <ul>
        {events.length === 0 ? (
          <li className="empty">No live activity yet.</li>
        ) : (
          events.map((event, index) => (
            <li key={`${event.event_name}-${index}`} className={classify(event.event_name)}>
              <strong>{event.event_name}</strong>
              <small>{event.topic}</small>
              <pre>{JSON.stringify(event.payload, null, 2)}</pre>
            </li>
          ))
        )}
      </ul>
    </section>
  )
}
