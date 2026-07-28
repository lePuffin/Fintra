import type { WebSocketEventDTO } from '../types/contracts'

export const NotificationsCenter = ({ events }: { events: WebSocketEventDTO[] }) => {
  return (
    <section className="notifications-center panel">
      <h2>Notifications Center</h2>
      <ul>
        {events.length === 0 ? (
          <li className="empty">No realtime notifications yet.</li>
        ) : (
          events.map((event, index) => (
            <li key={`${event.event_name}-${index}`}>
              <strong>{event.event_name}</strong>
              <small>{event.topic}</small>
            </li>
          ))
        )}
      </ul>
    </section>
  )
}
