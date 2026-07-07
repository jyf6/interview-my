<script setup lang="ts">
import { Send, SkipForward } from 'lucide-vue-next'
import { ref } from 'vue'

const props = defineProps<{
  disabled: boolean
}>()

const emit = defineEmits<{
  send: [content: string]
  skip: []
}>()

const text = ref('')

function submit() {
  const value = text.value.trim()
  if (!value || props.disabled) return
  emit('send', value)
  text.value = ''
}
</script>

<template>
  <div class="chat-input panel">
    <el-input
      v-model="text"
      :disabled="disabled"
      type="textarea"
      :autosize="{ minRows: 2, maxRows: 5 }"
      placeholder="慢慢说，想到哪儿写到哪儿..."
      @keydown.ctrl.enter.prevent="submit"
    />
    <div class="actions">
      <el-button :disabled="disabled" :icon="SkipForward" @click="emit('skip')">跳过话题</el-button>
      <el-button type="primary" :disabled="disabled || !text.trim()" :icon="Send" @click="submit">发送</el-button>
    </div>
  </div>
</template>

<style scoped>
.chat-input {
  padding: 12px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 10px;
}
</style>
