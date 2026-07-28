import type {
  ExposureSnapshotDTO,
  MeetingDTO,
  MeetingHistoryEntry,
  PositionDTO,
  ReportDTO,
  ThesisDTO,
  WebSocketEventDTO,
} from '../types/contracts'

export interface RuntimeState {
  meetings: MeetingDTO[]
  theses: ThesisDTO[]
  reports: ReportDTO[]
  selectedMeetingId: string | null
  meetingHistory: Record<string, MeetingHistoryEntry[]>
  positionsByPortfolio: Record<string, PositionDTO[]>
  exposureByPortfolio: Record<string, ExposureSnapshotDTO>
  meetingCostById: Record<string, string>
  notifications: WebSocketEventDTO[]
  loading: boolean
  error: string | null
}

export type RuntimeAction =
  | { type: 'set-loading'; payload: boolean }
  | { type: 'set-error'; payload: string | null }
  | { type: 'set-meetings'; payload: MeetingDTO[] }
  | { type: 'set-theses'; payload: ThesisDTO[] }
  | { type: 'set-reports'; payload: ReportDTO[] }
  | { type: 'set-selected-meeting'; payload: string | null }
  | { type: 'set-meeting-history'; payload: { meetingId: string; history: MeetingHistoryEntry[] } }
  | { type: 'set-meeting-cost'; payload: { meetingId: string; totalCost: string } }
  | { type: 'set-positions'; payload: { portfolioId: string; positions: PositionDTO[] } }
  | { type: 'set-exposure'; payload: { portfolioId: string; exposure: ExposureSnapshotDTO } }
  | { type: 'push-notification'; payload: WebSocketEventDTO }

export const initialRuntimeState: RuntimeState = {
  meetings: [],
  theses: [],
  reports: [],
  selectedMeetingId: null,
  meetingHistory: {},
  positionsByPortfolio: {},
  exposureByPortfolio: {},
  meetingCostById: {},
  notifications: [],
  loading: true,
  error: null,
}

export const runtimeReducer = (state: RuntimeState, action: RuntimeAction): RuntimeState => {
  switch (action.type) {
    case 'set-loading':
      return { ...state, loading: action.payload }
    case 'set-error':
      return { ...state, error: action.payload }
    case 'set-meetings':
      return { ...state, meetings: action.payload }
    case 'set-theses':
      return { ...state, theses: action.payload }
    case 'set-reports':
      return { ...state, reports: action.payload }
    case 'set-selected-meeting':
      return { ...state, selectedMeetingId: action.payload }
    case 'set-meeting-history':
      return {
        ...state,
        meetingHistory: {
          ...state.meetingHistory,
          [action.payload.meetingId]: action.payload.history,
        },
      }
    case 'set-meeting-cost':
      return {
        ...state,
        meetingCostById: {
          ...state.meetingCostById,
          [action.payload.meetingId]: action.payload.totalCost,
        },
      }
    case 'set-positions':
      return {
        ...state,
        positionsByPortfolio: {
          ...state.positionsByPortfolio,
          [action.payload.portfolioId]: action.payload.positions,
        },
      }
    case 'set-exposure':
      return {
        ...state,
        exposureByPortfolio: {
          ...state.exposureByPortfolio,
          [action.payload.portfolioId]: action.payload.exposure,
        },
      }
    case 'push-notification':
      return {
        ...state,
        notifications: [action.payload, ...state.notifications].slice(0, 100),
      }
    default:
      return state
  }
}
