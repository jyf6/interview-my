<script setup lang="ts">
import { computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { MessageCircle, RefreshCw } from 'lucide-vue-next'
import DebugPanels from '@/components/admin/DebugPanels.vue'
import StateFlowGraph from '@/components/admin/StateFlowGraph.vue'
import TurnTimeline from '@/components/admin/TurnTimeline.vue'
import { useSessionStore } from '@/stores/sessionStore'

const route = useRoute()
const router = useRouter()
const store = useSessionStore()
let timer: number | undefined

const sessionId = computed(() => route.params.sessionId as string)

async function refresh() {
  if (!sessionId.value) return
  await store.loadDebug(sessionId.value)
}

onMounted(async () => {
  await refresh()
  timer = window.setInterval(refresh, 2500)
})

onUnmounted(() => {
  if (timer) window.clearInterval(timer)
})
</script>

<template>
  <main class="page admin-debug" v-if="store.debugState">
    <header class="debug-header">
      <div>
        <h1>采访状态后台</h1>
        <p class="muted">Session: <span class="mono">{{ sessionId }}</span></p>
      </div>
      <div class="actions">
        <el-button :icon="MessageCircle" @click="router.push(`/interview/${sessionId}`)">打开聊天页</el-button>
        <el-button type="primary" :icon="RefreshCw" @click="refresh">刷新</el-button>
      </div>
    </header>

    <StateFlowGraph :state="store.debugState.state" />

    <div class="content-grid">
      <TurnTimeline :turns="store.debugState.turns" />
      <DebugPanels :debug="store.debugState" />
    </div>

    <section class="panel events">
      <h3>事件流</h3>
      <el-timeline>
        <el-timeline-item
          v-for="event in store.debugState.events"
          :key="event.id"
          :timestamp="event.created_at"
          placement="top"
        >
          <strong>{{ event.type }}</strong>
          <pre>{{ JSON.stringify(event.payload, null, 2) }}</pre>
        </el-timeline-item>
      </el-timeline>
    </section>
  </main>
</template>

<style scoped>
.admin-debug {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px;
}

.debug-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.actions {
  display: flex;
  gap: 8px;
}

h1 {
  margin: 0;
  font-size: 22px;
}

p {
  margin: 6px 0 0;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(360px, 0.85fr) minmax(520px, 1.15fr);
  gap: 14px;
}

.events {
  padding: 14px;
}

.events h3 {
  margin: 0 0 10px;
  font-size: 15px;
}

pre {
  max-height: 160px;
  padding: 8px;
  overflow: auto;
  border-radius: 6px;
  background: #f8fafc;
  font-size: 12px;
  white-space: pre-wrap;
}

@media (max-width: 1100px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
