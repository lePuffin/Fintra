import { describe, expect, it } from 'vitest'

import { FintraWebSocketClient } from '../lib/websocketClient'

describe('websocket client', () => {
  it('allows listener subscription lifecycle', () => {
    const client = new FintraWebSocketClient('ws://localhost:8000/api/v1/ws')
    const received: string[] = []

    const unsubscribe = client.subscribe((event) => {
      received.push(event.event_name)
    })

    unsubscribe()

    expect(received).toEqual([])
  })
})
