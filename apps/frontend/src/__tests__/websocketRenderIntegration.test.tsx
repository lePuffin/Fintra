import { useEffect } from 'react'

import { render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { useFintraRuntime } from '../hooks/useFintraRuntime'
import { RuntimeStoreProvider } from '../state/store'
import { useRuntimeStore } from '../state/runtimeContext'
import type { WebSocketEventDTO } from '../types/contracts'

class FakeApi {
  listMeetings = async () => []
  listTheses = async () => []
  listReports = async () => []
  getMeetingHistory = async () => []
  getMeetingCost = async () => ({ meeting_id: 'm1', total_cost: '0' })
  listPositions = async () => []
  getExposure = async () => ({
    portfolio_id: 'p1',
    open_positions: 0,
    short_positions: 0,
    total_positions: 0,
  })
}

class FakeWebSocket {
  private listener: ((event: WebSocketEventDTO) => void) | null = null

  connect() {}

  disconnect() {}

  subscribe(listener: (event: WebSocketEventDTO) => void) {
    this.listener = listener
    return () => {
      this.listener = null
    }
  }

  emit(event: WebSocketEventDTO) {
    this.listener?.(event)
  }
}

const fakeApi = new FakeApi() as never

const Harness = ({ ws }: { ws: FakeWebSocket }) => {
  useFintraRuntime({
    apiClient: fakeApi,
    websocketClient: ws,
  })
  const { state } = useRuntimeStore()

  useEffect(() => {
    ws.emit({
      topic: 'ws.vote_update',
      event_name: 'VoteUpdated',
      payload: { meeting_id: 'm1' },
    })
  }, [ws])

  return <p>Notifications: {state.notifications.length}</p>
}

describe('websocket event rendering integration', () => {
  it('pushes websocket events into runtime notifications state', async () => {
    const ws = new FakeWebSocket()

    render(
      <RuntimeStoreProvider>
        <Harness ws={ws} />
      </RuntimeStoreProvider>,
    )

    await waitFor(() => {
      expect(screen.getByText('Notifications: 1')).toBeInTheDocument()
    })
  })
})
