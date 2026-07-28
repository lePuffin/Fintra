import { render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { ActivityStream } from '../components/ActivityStream'
import type { WebSocketEventDTO } from '../types/contracts'

const buildEvent = (event_name: string, topic: string): WebSocketEventDTO => ({
  topic,
  event_name,
  payload: {},
})

describe('ActivityStream classification', () => {
  it('classifies research activity events into the research lane', () => {
    const events = [
      buildEvent('ResearchIngested', 'ws.research_activity'),
      buildEvent('FactExtracted', 'ws.research_activity'),
      buildEvent('LeadCreated', 'ws.research_activity'),
    ]

    const { container } = render(<ActivityStream events={events} />)

    const researchItems = container.querySelectorAll('li.research')
    expect(researchItems).toHaveLength(3)
  })

  it('keeps tool and memory events in their own lanes', () => {
    const events = [
      buildEvent('ToolInvoked', 'ws.tool_activity'),
      buildEvent('MemoryRecorded', 'ws.agent_status'),
    ]

    const { container } = render(<ActivityStream events={events} />)

    expect(container.querySelectorAll('li.tool')).toHaveLength(1)
    expect(container.querySelectorAll('li.memory')).toHaveLength(1)
  })
})
