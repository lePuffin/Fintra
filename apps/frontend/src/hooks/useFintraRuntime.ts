import { useCallback, useEffect, useMemo } from 'react'

import { FintraApiClient, createDefaultApiClient } from '../lib/apiClient'
import {
  type WebSocketClient,
  createDefaultWebSocketClient,
} from '../lib/websocketClient'
import { useRuntimeStore } from '../state/runtimeContext'

interface RuntimeDependencies {
  apiClient?: FintraApiClient
  websocketClient?: WebSocketClient
}

const normalizeRuntimeError = (error: unknown, fallback: string): string => {
  if (!(error instanceof Error)) {
    return fallback
  }
  const message = error.message.trim()
  if (message.toLowerCase() === 'failed to fetch') {
    return 'Unable to reach backend. Start the API server and retry.'
  }
  return message || fallback
}

export const useFintraRuntime = (
  dependencies?: RuntimeDependencies,
): {
  apiClient: FintraApiClient
  websocketClient: WebSocketClient
  refreshOverview: () => Promise<void>
  loadMeetingDetails: (meetingId: string) => Promise<void>
} => {
  const { dispatch } = useRuntimeStore()

  const apiClient = useMemo(
    () => dependencies?.apiClient ?? createDefaultApiClient(),
    [dependencies?.apiClient],
  )
  const websocketClient = useMemo(
    () => dependencies?.websocketClient ?? createDefaultWebSocketClient(),
    [dependencies?.websocketClient],
  )

  const refreshOverview = useCallback(async () => {
    dispatch({ type: 'set-loading', payload: true })
    dispatch({ type: 'set-error', payload: null })
    try {
      const [meetings, theses, reports] = await Promise.all([
        apiClient.listMeetings(),
        apiClient.listTheses(),
        apiClient.listReports(),
      ])
      dispatch({ type: 'set-meetings', payload: meetings })
      dispatch({ type: 'set-theses', payload: theses })
      dispatch({ type: 'set-reports', payload: reports })
      if (meetings[0]) {
        dispatch({ type: 'set-selected-meeting', payload: meetings[0].id })
      }
    } catch (error) {
      dispatch({
        type: 'set-error',
        payload: normalizeRuntimeError(error, 'Unable to load overview'),
      })
    } finally {
      dispatch({ type: 'set-loading', payload: false })
    }
  }, [apiClient, dispatch])

  const loadMeetingDetails = useCallback(async (meetingId: string) => {
    try {
      const [history, cost] = await Promise.all([
        apiClient.getMeetingHistory(meetingId),
        apiClient.getMeetingCost(meetingId),
      ])
      dispatch({ type: 'set-meeting-history', payload: { meetingId, history } })
      dispatch({
        type: 'set-meeting-cost',
        payload: { meetingId, totalCost: cost.total_cost },
      })
      const meetings = await apiClient.listMeetings()
      const meeting = meetings.find((item) => item.id === meetingId)
      if (meeting) {
        const [positions, exposure] = await Promise.all([
          apiClient.listPositions(meeting.portfolio_id),
          apiClient.getExposure(meeting.portfolio_id),
        ])
        dispatch({
          type: 'set-positions',
          payload: { portfolioId: meeting.portfolio_id, positions },
        })
        dispatch({
          type: 'set-exposure',
          payload: { portfolioId: meeting.portfolio_id, exposure },
        })
      }
    } catch (error) {
      dispatch({
        type: 'set-error',
        payload: normalizeRuntimeError(error, 'Unable to load meeting details'),
      })
    }
  }, [apiClient, dispatch])

  useEffect(() => {
    void refreshOverview()
    websocketClient.connect()
    const unsubscribe = websocketClient.subscribe((event) => {
      dispatch({ type: 'push-notification', payload: event })
    })
    return () => {
      unsubscribe()
      websocketClient.disconnect()
    }
  }, [dispatch, refreshOverview, websocketClient])

  return {
    apiClient,
    websocketClient,
    refreshOverview,
    loadMeetingDetails,
  }
}
