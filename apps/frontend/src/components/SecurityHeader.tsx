import type { MeetingDTO } from '../types/contracts'

export const SecurityHeader = ({
  meeting,
  thesisStatus,
  cost,
}: {
  meeting: MeetingDTO | undefined
  thesisStatus: string
  cost: string | undefined
}) => {
  if (!meeting) {
    return (
      <section className="panel security-header">
        <h2>Security Header</h2>
        <p>Select a meeting to inspect live state.</p>
      </section>
    )
  }

  return (
    <section className="panel security-header">
      <div>
        <h2>Meeting {meeting.id.slice(0, 8)}</h2>
        <p>
          {meeting.meeting_type} triggered by {meeting.trigger_type}
        </p>
      </div>
      <div className="metric-grid">
        <span>
          <strong>Status</strong>
          <em>{meeting.status}</em>
        </span>
        <span>
          <strong>Thesis</strong>
          <em>{thesisStatus}</em>
        </span>
        <span>
          <strong>Meeting Cost</strong>
          <em>${cost ?? '0.00'}</em>
        </span>
      </div>
    </section>
  )
}
