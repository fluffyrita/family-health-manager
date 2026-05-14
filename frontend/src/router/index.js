import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
  { path: '/chat', name: 'Chat', component: () => import('../views/Chat.vue') },
  { path: '/documents', name: 'Documents', component: () => import('../views/Documents.vue') },
  { path: '/members/:id', name: 'MemberDetail', component: () => import('../views/MemberDetail.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
