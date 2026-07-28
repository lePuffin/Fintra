import { NavLink, Route, Routes, useNavigate } from 'react-router-dom'
import { useState } from 'react'

import { CommandCenter } from './components/CommandCenter'
import { MeetingRoom } from './components/MeetingRoom'
import { NotificationsCenter } from './components/NotificationsCenter'
import { PortfolioView } from './components/PortfolioView'
import { useFintraRuntime } from './hooks/useFintraRuntime'
import { useRuntimeStore } from './state/runtimeContext'
import './App.css'

function App() {
  const navigate = useNavigate()
  const { state, dispatch } = useRuntimeStore()
  const { apiClient, loadMeetingDetails, refreshOverview } = useFintraRuntime()
  const [isRunningDemo, setIsRunningDemo] = useState(false)

  const selectMeeting = (meetingId: string) => {
    dispatch({ type: 'set-selected-meeting', payload: meetingId })
    void loadMeetingDetails(meetingId)
    navigate('/meeting-room')
  }

  const runDemoCycle = async () => {
    setIsRunningDemo(true)
    dispatch({ type: 'set-error', payload: null })
    try {
      const result = await apiClient.runDemoAgentCycle()
      await refreshOverview()
      selectMeeting(result.meeting_id)
    } catch (error) {
      dispatch({
        type: 'set-error',
        payload: error instanceof Error ? error.message : 'Unable to run demo agent cycle',
      })
    } finally {
      setIsRunningDemo(false)
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <h1>Fintra Command Grid</h1>
          <p>Operator-facing decision room wired to live backend REST and websocket contracts.</p>
        </div>
        <nav>
          <NavLink to="/">Command Center</NavLink>
          <NavLink to="/meeting-room">Meeting Room</NavLink>
          <NavLink to="/portfolio">Portfolio</NavLink>
          <NavLink to="/notifications">Notifications</NavLink>
        </nav>
      </header>

      {state.error ? (
        <div className="error-banner" role="alert">
          <p>{state.error}</p>
          <button type="button" onClick={() => void refreshOverview()}>
            Retry Connection
          </button>
        </div>
      ) : null}

      <main>
        <Routes>
          <Route
            path="/"
            element={
              <CommandCenter
                state={state}
                onSelectMeeting={selectMeeting}
                onRunDemo={runDemoCycle}
                isRunningDemo={isRunningDemo}
              />
            }
          />
          <Route
            path="/meeting-room"
            element={
              <MeetingRoom
                state={state}
                apiClient={apiClient}
                loadMeetingDetails={loadMeetingDetails}
              />
            }
          />
          <Route path="/portfolio" element={<PortfolioView state={state} />} />
          <Route
            path="/notifications"
            element={<NotificationsCenter events={state.notifications} />}
          />
        </Routes>
      </main>
    </div>
  )
}

export default App
