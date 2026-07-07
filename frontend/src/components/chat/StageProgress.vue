<script setup lang="ts">
const props = defineProps<{
  state: Record<string, any>
}>()

const labels: Record<string, string> = {
  opening: '开场',
  childhood: '童年',
  education: '求学',
  career: '职业',
  family: '家庭',
  later_life: '感悟',
  closing: '收尾'
}
</script>

<template>
  <div class="stage-progress panel">
    <div
      v-for="(stageState, stageId) in props.state.stage_states ?? {}"
      :key="stageId"
      class="stage-item"
      :class="stageState.status"
    >
      <span class="dot" />
      <span>{{ labels[String(stageId)] ?? stageId }}</span>
    </div>
  </div>
</template>

<style scoped>
.stage-progress {
  display: flex;
  gap: 10px;
  align-items: center;
  overflow-x: auto;
  padding: 10px 12px;
}

.stage-item {
  display: flex;
  flex: 0 0 auto;
  gap: 6px;
  align-items: center;
  color: #697586;
  font-size: 13px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #c9d1dc;
}

.stage-item.active {
  color: #0f766e;
  font-weight: 700;
}

.stage-item.active .dot {
  background: #14b8a6;
}

.stage-item.completed {
  color: #2563eb;
}

.stage-item.completed .dot {
  background: #3b82f6;
}
</style>
