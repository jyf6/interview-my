<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Plus } from 'lucide-vue-next'
import { useSessionStore } from '@/stores/sessionStore'

const store = useSessionStore()
const router = useRouter()

onMounted(() => {
  store.refreshSessions()
})

async function createAndOpen() {
  const id = await store.startSession()
  await store.refreshSessions()
  router.push(`/admin/interviews/${id}`)
}
</script>

<template>
  <main class="page admin-list">
    <header>
      <div>
        <h1>采访会话</h1>
        <p class="muted">查看已有采访，或新建一个 MVP 测试会话。</p>
      </div>
      <el-button type="primary" :icon="Plus" @click="createAndOpen">新建会话</el-button>
    </header>

    <section class="panel">
      <el-table :data="store.sessions" style="width: 100%">
        <el-table-column prop="id" label="Session ID" min-width="260" />
        <el-table-column prop="current_stage" label="当前阶段" width="140" />
        <el-table-column prop="status" label="状态" width="120" />
        <el-table-column prop="updated_at" label="更新时间" min-width="220" />
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button size="small" @click="router.push(`/interview/${row.id}`)">聊天页</el-button>
            <el-button size="small" type="primary" @click="router.push(`/admin/interviews/${row.id}`)">后台</el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>
  </main>
</template>

<style scoped>
.admin-list {
  padding: 22px;
}

header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

h1 {
  margin: 0;
  font-size: 22px;
}

p {
  margin: 6px 0 0;
}
</style>
