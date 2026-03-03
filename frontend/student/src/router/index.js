import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
  },
  {
    path: '/',
    component: () => import('../components/Layout.vue'),
    redirect: '/home',
    children: [
      { path: 'home', name: 'Home', component: () => import('../views/Home.vue'), meta: { title: '首页' } },
      { path: 'chat/:agentId', name: 'Chat', component: () => import('../views/chat/Index.vue'), meta: { title: 'AI对话', requiresAuth: true } },
      { path: 'history', name: 'History', component: () => import('../views/chat/History.vue'), meta: { title: '对话历史', requiresAuth: true } },
      { path: 'history/:chatId', name: 'HistoryDetail', component: () => import('../views/chat/Index.vue'), meta: { title: '历史对话', requiresAuth: true } },
      { path: 'reports', name: 'Reports', component: () => import('../views/Reports.vue'), meta: { title: '我的报告', requiresAuth: true } },
      { path: 'discussions', name: 'Discussions', component: () => import('../views/discussion/Index.vue'), meta: { title: '班级讨论' } },
      { path: 'discussions/:id', name: 'DiscussionDetail', component: () => import('../views/discussion/Detail.vue'), meta: { title: '讨论详情' } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

function isTokenExpired(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    return payload.exp * 1000 < Date.now()
  } catch { return true }
}

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('student_token')
  if (token && isTokenExpired(token)) {
    localStorage.removeItem('student_token')
    localStorage.removeItem('student_id')
    if (to.path !== '/login') return next('/login')
  }
  if (to.meta.requiresAuth && !localStorage.getItem('student_id')) {
    next('/login')
  } else {
    next()
  }
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - AI阅读` : 'AI阅读'
})

export default router
