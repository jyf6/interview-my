import { apiClient } from './client'
import type { DebugState, SendTurnResponse, SessionDetail, SessionSummary } from '@/types'

export async function createSession(intervieweeId?: string) {
  const { data } = await apiClient.post<SessionDetail>('/interview/sessions', {
    interviewee_id: intervieweeId
  })
  return data
}

export async function listSessions() {
  const { data } = await apiClient.get<SessionSummary[]>('/interview/sessions')
  return data
}

export async function getSession(sessionId: string) {
  const { data } = await apiClient.get<SessionDetail>(`/interview/sessions/${sessionId}`)
  return data
}

export async function sendTurn(sessionId: string, content: string) {
  const { data } = await apiClient.post<SendTurnResponse>(`/interview/sessions/${sessionId}/turns`, {
    content,
    client_action: 'message'
  })
  return data
}

export async function skipTopic(sessionId: string) {
  const { data } = await apiClient.post<SendTurnResponse>(`/interview/sessions/${sessionId}/skip`)
  return data
}

export async function getDebugState(sessionId: string) {
  const { data } = await apiClient.get<DebugState>(`/admin/interviews/${sessionId}/debug-state`)
  return data
}
