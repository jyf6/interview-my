<script setup lang="ts">
import type { DebugState } from '@/types'

defineProps<{
  debug: DebugState
}>()
</script>

<template>
  <div class="debug-grid">
    <section class="panel block">
      <h3>当前阶段状态</h3>
      <pre>{{ JSON.stringify(debug.state.stage_states?.[debug.state.current_stage], null, 2) }}</pre>
    </section>

    <section class="panel block">
      <h3>Focus Stack</h3>
      <pre>{{ JSON.stringify(debug.state.focus_stack, null, 2) }}</pre>
    </section>

    <section class="panel block">
      <h3>最近路由 / WPA</h3>
      <pre>{{ JSON.stringify({ route: debug.state.last_route, wpa: debug.state.last_wpa }, null, 2) }}</pre>
    </section>

    <section class="panel block">
      <h3>事实卡片</h3>
      <div v-if="debug.fact_cards.length === 0" class="muted">暂无事实卡片</div>
      <div v-for="card in debug.fact_cards" :key="card.id" class="fact-card">
        <strong>{{ card.stage_id }}</strong>
        <span>置信度 {{ card.confidence }}</span>
        <p>{{ card.content }}</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.debug-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.block {
  min-height: 180px;
  padding: 14px;
}

h3 {
  margin: 0 0 10px;
  font-size: 15px;
}

pre {
  max-height: 260px;
  margin: 0;
  overflow: auto;
  color: #334155;
  font-size: 12px;
  white-space: pre-wrap;
}

.fact-card {
  padding: 10px 0;
  border-top: 1px solid #e5e7eb;
}

.fact-card:first-of-type {
  border-top: 0;
}

.fact-card span {
  margin-left: 8px;
  color: #64748b;
  font-size: 12px;
}

.fact-card p {
  margin: 6px 0 0;
  line-height: 1.6;
}
</style>
