export type UserRoute =
  | 'normal_interview'
  | 'mild_emotional_guidance'
  | 'strong_emotional_guidance'
  | 'resistance_turn'
  | 'implicit_low_engagement'

export type StageRoute = 'stay' | 'temporary_jump' | 'temporary_return' | 'advance' | 'end'

export interface SessionSummary {
  id: string
  interviewee_id?: string | null
  current_stage: string
  status: string
  created_at: string
  updated_at: string
}

export interface InterviewTurn {
  id: string
  session_id: string
  stage_id: string
  speaker: 'user' | 'assistant'
  content: string
  meta: Record<string, unknown>
  created_at: string
}

export interface StageProgressItem {
  stage_id: string
  label: string
  status: 'pending' | 'active' | 'completed'
}

export interface StageProgress {
  completed_stages: string[]
  current_stage: string
  total_stages: number
  stages: StageProgressItem[]
}

export interface SessionDetail {
  session: SessionSummary
  state: Record<string, any>
  turns: InterviewTurn[]
}

export interface SendTurnResponse {
  turn_id: string
  assistant_reply: string
  current_stage: string
  stage_label: string
  stage_progress: StageProgress
  state: Record<string, any>
}

export interface DebugEvent {
  id: string
  session_id: string
  type: string
  payload: Record<string, unknown>
  created_at: string
}

export interface FactCard {
  id: string
  session_id: string
  stage_id: string
  type: string
  content: string
  confidence: number
  source_turn_ids: string[]
  meta: Record<string, unknown>
  created_at: string
}

export interface DebugState {
  session: SessionSummary
  state: Record<string, any>
  turns: InterviewTurn[]
  events: DebugEvent[]
  fact_cards: FactCard[]
  conflicts: Record<string, unknown>[]
}
