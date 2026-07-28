import { MemoryRouter } from 'react-router-dom'
import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import { describe, expect, it } from 'vitest'

import App from '../App'
import { RuntimeStoreProvider } from '../state/store'

vi.mock('../hooks/useFintraRuntime', () => ({
  useFintraRuntime: () => ({
    apiClient: {
      requestDecision: async () => ({}) as never,
    },
    websocketClient: {
      connect: () => {},
      disconnect: () => {},
      subscribe: () => () => {},
    },
    refreshOverview: async () => {},
    loadMeetingDetails: async () => {},
  }),
}))

describe('navigation smoke', () => {
  it('renders top-level navigation labels', () => {
    render(
      <RuntimeStoreProvider>
        <MemoryRouter>
          <App />
        </MemoryRouter>
      </RuntimeStoreProvider>,
    )

    expect(screen.getByText('Command Center')).toBeInTheDocument()
    expect(screen.getByText('Meeting Room')).toBeInTheDocument()
    expect(screen.getByText('Portfolio')).toBeInTheDocument()
    expect(screen.getByText('Notifications')).toBeInTheDocument()
  })
})
