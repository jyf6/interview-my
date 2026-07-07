<script setup lang="ts">
import type { InterviewTurn } from '@/types'

defineProps<{
  turns: InterviewTurn[]
  sending: boolean
}>()
</script>

<template>
  <div class="message-list">
    <div v-for="turn in turns" :key="turn.id" class="message-row" :class="turn.speaker">
      <div class="bubble">
        <div class="speaker">{{ turn.speaker === 'assistant' ? '采访者' : '我' }}</div>
        <div class="content">{{ turn.content }}</div>
      </div>
    </div>
    <div v-if="sending" class="message-row assistant">
      <div class="bubble pending">
        <div class="speaker">采访者</div>
        <div class="content">正在整理下一句...</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.message-list {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 14px;
  min-height: 0;
  padding: 20px;
  overflow-y: auto;
}

.message-row {
  display: flex;
}

.message-row.user {
  justify-content: flex-end;
}

.message-row.assistant {
  justify-content: flex-start;
}

.bubble {
  max-width: min(680px, 78%);
  padding: 12px 14px;
  border: 1px solid #dfe5ec;
  border-radius: 8px;
  background: #fff;
  line-height: 1.7;
}

.user .bubble {
  border-color: #bfdbfe;
  background: #eff6ff;
}

.speaker {
  margin-bottom: 4px;
  color: #64748b;
  font-size: 12px;
}

.content {
  white-space: pre-wrap;
}

.pending {
  color: #64748b;
}
</style>
