<script setup lang="ts">
import { VueFlow, type Edge, type Node } from '@vue-flow/core'
import { computed } from 'vue'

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

const stageOrder = ['opening', 'childhood', 'education', 'career', 'family', 'later_life', 'closing']

const nodes = computed<Node[]>(() =>
  stageOrder.map((stageId, index) => {
    const status = props.state.stage_states?.[stageId]?.status ?? 'pending'
    return {
      id: stageId,
      position: { x: index * 170, y: 60 },
      data: { label: labels[stageId] },
      class: `${status} ${props.state.current_stage === stageId ? 'current' : ''}`
    }
  })
)

const edges = computed<Edge[]>(() => {
  const base = stageOrder.slice(0, -1).map((stageId, index) => ({
    id: `${stageId}-${stageOrder[index + 1]}`,
    source: stageId,
    target: stageOrder[index + 1],
    animated: props.state.current_stage === stageId
  }))
  const stack = props.state.focus_stack ?? []
  const jumpEdges = stack.map((item: any, index: number) => ({
    id: `jump-${index}`,
    source: item.from_stage,
    target: item.target_stage,
    animated: true,
    style: { strokeDasharray: '6 4', stroke: '#f97316' }
  }))
  return [...base, ...jumpEdges]
})
</script>

<template>
  <div class="flow panel">
    <VueFlow :nodes="nodes" :edges="edges" fit-view-on-init :nodes-draggable="false" :nodes-connectable="false" />
  </div>
</template>

<style>
.flow {
  height: 220px;
}

.vue-flow__node {
  width: 108px;
  border: 1px solid #cfd8e3;
  border-radius: 8px;
  background: #fff;
  color: #334155;
  font-size: 13px;
}

.vue-flow__node.completed {
  border-color: #93c5fd;
  background: #eff6ff;
}

.vue-flow__node.active,
.vue-flow__node.current {
  border-color: #2dd4bf;
  background: #f0fdfa;
  color: #0f766e;
  font-weight: 700;
}
</style>
