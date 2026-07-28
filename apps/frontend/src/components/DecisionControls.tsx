import { useState } from 'react'

import type { FintraApiClient } from '../lib/apiClient'
import type { DecisionType, ThesisDTO } from '../types/contracts'

const decisionOptions: DecisionType[] = ['BUY', 'SELL', 'SHORT', 'COVER', 'HOLD', 'DROP']

export const DecisionControls = ({
  apiClient,
  meetingId,
  theses,
  onComplete,
}: {
  apiClient: FintraApiClient
  meetingId: string | null
  theses: ThesisDTO[]
  onComplete: () => Promise<void>
}) => {
  const [decisionType, setDecisionType] = useState<DecisionType>('HOLD')
  const [confidence, setConfidence] = useState(70)
  const [rationale, setRationale] = useState('Operator-reviewed decision.')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [message, setMessage] = useState('')

  const activeThesis = theses[0]

  const submitDecision = async () => {
    if (!meetingId || !activeThesis) {
      return
    }
    setIsSubmitting(true)
    setMessage('Submitting decision...')
    try {
      await apiClient.requestDecision(meetingId, {
        thesis_id: activeThesis.id,
        actor_role: 'Portfolio Manager',
        decision_type: decisionType,
        confidence,
        rationale,
        position_size: null,
      })
      setMessage('Decision submitted successfully.')
      await onComplete()
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Unable to submit decision')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className="panel decision-controls">
      <header>
        <h3>Human Controls</h3>
        <p>Portfolio Manager can issue the final decision through the live backend endpoint.</p>
      </header>

      <label>
        Decision
        <select value={decisionType} onChange={(event) => setDecisionType(event.target.value as DecisionType)}>
          {decisionOptions.map((option) => (
            <option key={option} value={option}>
              {option}
            </option>
          ))}
        </select>
      </label>

      <label>
        Confidence
        <input
          type="range"
          min={0}
          max={100}
          value={confidence}
          onChange={(event) => setConfidence(Number(event.target.value))}
        />
        <span>{confidence}%</span>
      </label>

      <label>
        Rationale
        <textarea value={rationale} onChange={(event) => setRationale(event.target.value)} />
      </label>

      <button type="button" disabled={isSubmitting || !meetingId || !activeThesis} onClick={submitDecision}>
        {isSubmitting ? 'Submitting...' : 'Submit Final Decision'}
      </button>

      <div className="control-row">
        <button type="button" disabled>
          Pause (backend endpoint pending)
        </button>
        <button type="button" disabled>
          Resume (backend endpoint pending)
        </button>
        <button type="button" disabled>
          Request Analysis (backend endpoint pending)
        </button>
      </div>

      {message ? <p className="control-message">{message}</p> : null}
    </section>
  )
}
