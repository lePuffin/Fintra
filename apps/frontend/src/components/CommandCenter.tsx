import type { RuntimeState } from '../state/model'

export const CommandCenter = ({
  state,
  onSelectMeeting,
  onRunDemo,
  isRunningDemo,
}: {
  state: RuntimeState
  onSelectMeeting: (meetingId: string) => void
  onRunDemo: () => Promise<void>
  isRunningDemo: boolean
}) => {
  const activeMeetings = state.meetings.filter((meeting) => meeting.status !== 'completed')
  const latestReports = state.reports.slice(0, 5)
  const latestAlerts = state.notifications.slice(0, 5)

  return (
    <section className="command-center">
      <article className="panel">
        <h2>Agent Runtime</h2>
        <p>Trigger one deterministic agent cycle to populate meeting discussion, votes, and decision output.</p>
        <button type="button" onClick={() => void onRunDemo()} disabled={isRunningDemo}>
          {isRunningDemo ? 'Running agent cycle...' : 'Run Demo Agent Cycle'}
        </button>
      </article>

      <article className="panel">
        <h2>Active Meetings</h2>
        <ul>
          {activeMeetings.length === 0 ? (
            <li className="empty">No active meetings currently.</li>
          ) : (
            activeMeetings.map((meeting) => (
              <li key={meeting.id}>
                <button type="button" onClick={() => onSelectMeeting(meeting.id)}>
                  <strong>{meeting.id.slice(0, 8)}</strong>
                  <span>{meeting.meeting_type}</span>
                </button>
              </li>
            ))
          )}
        </ul>
      </article>

      <article className="panel">
        <h2>Recent Reports</h2>
        <ul>
          {latestReports.length === 0 ? (
            <li className="empty">No reports published yet.</li>
          ) : (
            latestReports.map((report) => (
              <li key={report.id}>
                <strong>{report.id.slice(0, 8)}</strong>
                <span>Meeting {report.meeting_id.slice(0, 8)}</span>
                <small>v{report.current_version}</small>
              </li>
            ))
          )}
        </ul>
      </article>

      <article className="panel">
        <h2>Monitoring Alerts</h2>
        <ul>
          {latestAlerts.length === 0 ? (
            <li className="empty">No alerts raised from realtime stream.</li>
          ) : (
            latestAlerts.map((event, index) => (
              <li key={`${event.event_name}-${index}`}>
                <strong>{event.event_name}</strong>
                <small>{event.topic}</small>
              </li>
            ))
          )}
        </ul>
      </article>
    </section>
  )
}
