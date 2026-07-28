export type ThesisStatus =
  | 'DISCOVERED'
  | 'RESEARCHING'
  | 'UNDER_REVIEW'
  | 'APPROVED'
  | 'REJECTED'
  | 'HOLD'
  | 'ACTIVE'
  | 'CLOSED'
  | 'ARCHIVED'

export type DecisionType = 'BUY' | 'SELL' | 'SHORT' | 'COVER' | 'HOLD' | 'DROP'
export type VoteType = 'strong_buy' | 'buy' | 'hold' | 'sell' | 'strong_sell'

export interface ThesisDTO {
  id: string
  portfolio_id: string
  status: ThesisStatus
  current_version: number
}

export interface ThesisVersionDTO {
  thesis_id: string
  version_number: number
  direction: string
  confidence: number
  thesis_markdown: string
}

export interface MeetingDTO {
  id: string
  constitution_id: string
  portfolio_id: string
  meeting_type: string
  trigger_type: string
  status: string
  started_at: string | null
  ended_at: string | null
}

export interface VoteDTO {
  meeting_id: string
  agent_id: string
  vote: VoteType
  confidence: number
}

export interface DecisionDTO {
  meeting_id: string
  decision_type: DecisionType
  confidence: number
  position_size: string | null
  rationale: string
  trade_action: string | null
  resulting_thesis_status: ThesisStatus
}

export interface MeetingHistoryEntry {
  entry_type: 'message' | 'vote' | 'decision'
  agent_id: string | null
  content: string | null
  message_type: string | null
  vote: VoteType | null
  confidence: number | null
  decision_type: DecisionType | null
  rationale: string | null
}

export interface ReportDTO {
  id: string
  meeting_id: string
  current_version: number
}

export interface ReportVersionDTO {
  report_id: string
  version_number: number
  markdown_content: string
  json_content: {
    meeting_id: string
    meeting_type: string
    status: string
    votes: Array<{
      agent_id: string
      vote: VoteType
      confidence: number
    }>
    decision: {
      decision_type: DecisionType
      confidence: number
      rationale: string
      position_size: string | null
    }
  }
}

export interface PositionDTO {
  id: string
  portfolio_id: string
  thesis_id: string
  security_id: string
  direction: string
  status: string
}

export interface ExposureSnapshotDTO {
  portfolio_id: string
  open_positions: number
  short_positions: number
  total_positions: number
}

export interface WebSocketEventDTO {
  topic: string
  event_name: string
  payload: Record<string, string | number | null>
}
