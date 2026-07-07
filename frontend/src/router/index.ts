import { createRouter, createWebHistory } from 'vue-router'
import ChatPage from '@/views/ChatPage.vue'
import AdminDebugPage from '@/views/AdminDebugPage.vue'
import AdminListPage from '@/views/AdminListPage.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/interview' },
    { path: '/interview/:sessionId?', name: 'interview', component: ChatPage },
    { path: '/admin/interviews', name: 'admin-list', component: AdminListPage },
    { path: '/admin/interviews/:sessionId', name: 'admin-debug', component: AdminDebugPage }
  ]
})
