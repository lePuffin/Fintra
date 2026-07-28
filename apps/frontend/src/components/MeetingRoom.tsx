import { useEffect } from 'react'

import type { FintraApiClient } from '../lib/apiClient'
import type { RuntimeState } from '../state/model'
import { ActivityStream } from './ActivityStream'
import { AgentCards } from './AgentCards'
import { ConsensusBanner } from './ConsensusBanner'
import { DecisionControls } from './DecisionControls'
import { DiscussionArea } from './DiscussionArea'
import { SecurityHeader } from './SecurityHeader'

export const MeetingRoom = ({
  state,
  apiClient,
  loadMeetingDetails,
}: {
  state: RuntimeState
  apiClient: FintraApiClient
  loadMeetingDetails: (meetingId: string) => Promise<void>
}) => {
  const selectedMeeting = state.meetings.find((meeting) => meeting.id === state.selectedMeetingId)
  const history = selectedMeeting
    ? (state.meetingHistory[selectedMeeting.id] ?? [])
    : []

  useEffect(() => {
    if (!selectedMeeting) {
      return
    }
    void loadMeetingDetails(selectedMeeting.id)
  }, [loadMeetingDetails, selectedMeeting])

  const decisionEntry = history.find((entry) => entry.entry_type === 'decision')
  const thesisStatus = decisionEntry?.decision_type ? 'UPDATED' : 'UNDER_REVIEW'

  return (
    <section className="meeting-room">
      <SecurityHeader
        meeting={selectedMeeting}
        thesisStatus={thesisStatus}
        cost={selectedMeeting ? state.meetingCostById[selectedMeeting.id] : undefined}
      />
      <ConsensusBanner history={history} />
      <div className="meeting-grid">
        <DiscussionArea history={history} />
        <ActivityStream events={state.notifications} />
      </div>
      <AgentCards history={history} />
      <DecisionControls
        apiClient={apiClient}
        meetingId={selectedMeeting?.id ?? null}
        theses={state.theses}
        onComplete={async () => {
          if (!selectedMeeting) {
            return
          }
          await loadMeetingDetails(selectedMeeting.id)
        }}
      />
    </section>
  )
}
