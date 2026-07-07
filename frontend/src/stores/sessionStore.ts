import { defineStore } from 'pinia'
import { createSession, getDebugState, getSession, listSessions, sendTurn, skipTopic } from '@/api/interview'
import type { DebugState, InterviewTurn, SessionSummary } from '@/types'

export const useSessionStore = defineStore('session', {
  state: () => ({
    currentSession: null as SessionSummary | null,
    turns: [] as InterviewTurn[],
    state: {} as Record<string, any>,
    sessions: [] as SessionSummary[],
    debugState: null as DebugState | null,
    loading: false,
    sending: false
  }),
  getters: {
    stageProgress(state) {
      const stageStates = state.state?.stage_states ?? {}
      return Object.keys(stageStates).map((stageId) => ({
        stageId,
        status: stageStates[stageId].status,
        label: stageId
      }))
    }
  },
  actions: {
    async startSession() {
      this.loading = true
      try {
        const detail = await createSession()
        this.currentSession = detail.session
        this.turns = detail.turns
        this.state = detail.state
        return detail.session.id
      } finally {
        this.loading = false
      }
    },
    async loadSession(sessionId: string) {
      this.loading = true
      try {
        const detail = await getSession(sessionId)
        this.currentSession = detail.session
        this.turns = detail.turns
        this.state = detail.state
      } finally {
        this.loading = false
      }
    },
    async submitTurn(content: string) {
      if (!this.currentSession) return
      this.sending = true
      const tempUserTurn: InterviewTurn = {
        id: `local-${Date.now()}`,
        session_id: this.currentSession.id,
        stage_id: this.state.current_stage,
        speaker: 'user',
        content,
        meta: {},
        created_at: new Date().toISOString()
      }
      this.turns.push(tempUserTurn)
      try {
        const result = await sendTurn(this.currentSession.id, content)
        this.state = result.state
        await this.loadSession(this.currentSession.id)
      } finally {
        this.sending = false
      }
    },
    async skipCurrentTopic() {
      if (!this.currentSession) return
      this.sending = true
      try {
        const result = await skipTopic(this.currentSession.id)
        this.state = result.state
        await this.loadSession(this.currentSession.id)
      } finally {
        this.sending = false
      }
    },
    async refreshSessions() {
      this.sessions = await listSessions()
    },
    async loadDebug(sessionId: string) {
      this.debugState = await getDebugState(sessionId)
    }
  }
})
