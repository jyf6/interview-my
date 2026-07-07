<script setup lang="ts">
import type { InterviewTurn } from '@/types'

defineProps<{
  turns: InterviewTurn[]
}>()
</script>

<template>
  <section class="panel timeline">
    <h3>Turn 时间线</h3>
    <div v-for="turn in turns" :key="turn.id" class="turn">
      <div class="turn-head">
        <strong>{{ turn.speaker === 'assistant' ? '采访者' : '用户' }}</strong>
        <span>{{ turn.stage_id }}</span>
      </div>
      <p>{{ turn.content }}</p>
      <pre v-if="Object.keys(turn.meta ?? {}).length">{{ JSON.stringify(turn.meta, null, 2) }}</pre>
    </div>
  </section>
</template>

<style scoped>
.timeline {
  padding: 14px;
}

h3 {
  margin: 0 0 10px;
  font-size: 15px;
}

.turn {
  padding: 12px 0;
  border-top: 1px solid #e5e7eb;
}

.turn:first-of-type {
  border-top: 0;
}

.turn-head {
  display: flex;
  justify-content: space-between;
  color: #475569;
  font-size: 13px;
}

p {
  margin: 6px 0;
  line-height: 1.6;
}

pre {
  max-height: 180px;
  padding: 8px;
  overflow: auto;
  border-radius: 6px;
  background: #f8fafc;
  font-size: 12px;
  white-space: pre-wrap;
}
</style>
