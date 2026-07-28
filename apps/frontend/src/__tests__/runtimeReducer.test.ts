import { describe, expect, it } from 'vitest'

import { initialRuntimeState, runtimeReducer } from '../state/model'

describe('runtimeReducer', () => {
  it('stores meeting history and pushes notifications', () => {
    const withHistory = runtimeReducer(initialRuntimeState, {
      type: 'set-meeting-history',
      payload: {
        meetingId: 'meeting-1',
        history: [
          {
            entry_type: 'message',
            agent_id: 'agent-1',
            content: 'hello',
            message_type: 'discussion',
            vote: null,
            confidence: null,
            decision_type: null,
            rationale: null,
          },
        ],
      },
    })

    expect(withHistory.meetingHistory['meeting-1']).toHaveLength(1)

    const withNotification = runtimeReducer(withHistory, {
      type: 'push-notification',
      payload: {
        topic: 'ws.vote_update',
        event_name: 'VoteUpdated',
        payload: { meeting_id: 'meeting-1' },
      },
    })

    expect(withNotification.notifications[0]?.event_name).toBe('VoteUpdated')
  })
})
