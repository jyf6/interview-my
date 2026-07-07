<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Settings } from 'lucide-vue-next'
import ChatInput from '@/components/chat/ChatInput.vue'
import MessageList from '@/components/chat/MessageList.vue'
import StageProgress from '@/components/chat/StageProgress.vue'
import { useSessionStore } from '@/stores/sessionStore'

const route = useRoute()
const router = useRouter()
const store = useSessionStore()

const currentStageLabel = computed(() => {
  const current = store.state?.current_stage
  const map: Record<string, string> = {
    opening: '开场/建立信任',
    childhood: '童年往事',
    education: '求学与青年',
    career: '职业生涯',
    family: '家庭与情感',
    later_life: '晚年感悟/寄语',
    closing: '收尾'
  }
  return map[current] ?? current ?? '准备中'
})

onMounted(async () => {
  const sessionId = route.params.sessionId as string | undefined
  if (sessionId) {
    await store.loadSession(sessionId)
    return
  }
  const id = await store.startSession()
  await router.replace(`/interview/${id}`)
})

async function send(content: string) {
  await store.submitTurn(content)
}
</script>

<template>
  <main class="page chat-page">
    <header class="chat-header">
      <div>
        <h1>人生故事采访</h1>
        <p>正在聊：{{ currentStageLabel }}</p>
      </div>
      <el-button :icon="Settings" @click="router.push(`/admin/interviews/${store.currentSession?.id}`)">后台状态</el-button>
    </header>

    <StageProgress :state="store.state" />

    <section class="chat-shell panel">
      <MessageList :turns="store.turns" :sending="store.sending" />
      <ChatInput :disabled="store.sending || store.loading" @send="send" @skip="store.skipCurrentTopic" />
    </section>
  </main>
</template>

<style scoped>
.chat-page {
  display: grid;
  grid-template-rows: auto auto minmax(0, 1fr);
  gap: 12px;
  height: 100vh;
  padding: 18px;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

h1 {
  margin: 0;
  font-size: 22px;
}

p {
  margin: 6px 0 0;
  color: #64748b;
}

.chat-shell {
  display: flex;
  flex-direction: column;
  min-height: 0;
}
</style>
