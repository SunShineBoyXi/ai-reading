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
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/dashboard/Index.vue'), meta: { title: '数据概览' } },
      { path: 'tasks', name: 'Tasks', component: () => import('../views/task/Index.vue'), meta: { title: '阅读任务' } },
      { path: 'pending-review', name: 'PendingReview', component: () => import('../views/review/Index.vue'), meta: { title: '待批阅报告' } },
      { path: 'review/:id', name: 'ReviewDetail', component: () => import('../views/review/Detail.vue'), meta: { title: '批阅报告' } },
      { path: 'students', name: 'Students', component: () => import('../views/student/Index.vue'), meta: { title: '学生管理' } },
      { path: 'discussions', name: 'Discussions', component: () => import('../views/discussion/Index.vue'), meta: { title: '班级讨论' } },
      { path: 'statistics', name: 'Statistics', component: () => import('../views/statistics/Index.vue'), meta: { title: '数据统计' } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory('/teacher/'),
  routes,
})

function isTokenExpired(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    return payload.exp * 1000 < Date.now()
  } catch { return true }
}

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (token && isTokenExpired(token)) {
    localStorage.removeItem('token')
    if (to.path !== '/login') return next('/login')
  }
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/')
  } else {
    // 教师端只允许教师角色访问
    const role = parseInt(localStorage.getItem('role') || '2')
    if (to.meta.requiresAuth && role !== 2) {
      alert('教师端仅供教师使用')
      localStorage.clear()
      next('/login')
      return
    }
    next()
  }
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 教师端` : '教师端'
})

export default router
