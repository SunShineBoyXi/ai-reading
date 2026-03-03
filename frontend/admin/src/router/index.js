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
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/dashboard/Index.vue'), meta: { title: '数据概览', roles: [0, 1] } },
      { path: 'users', name: 'Users', component: () => import('../views/user/Index.vue'), meta: { title: '用户管理', roles: [0, 1] } },
      { path: 'classes', name: 'Classes', component: () => import('../views/class/Index.vue'), meta: { title: '班级管理', roles: [0, 1] } },
      { path: 'questions', name: 'Questions', component: () => import('../views/question/Index.vue'), meta: { title: '题目管理', roles: [0, 1] } },
      { path: 'statistics', name: 'Statistics', component: () => import('../views/statistics/Index.vue'), meta: { title: '数据统计', roles: [0, 1] } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory('/admin/'),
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
    // 管理端只允许超管和管理员访问
    if (to.meta.requiresAuth) {
      const role = parseInt(localStorage.getItem('role') || '2')
      if (role !== 0 && role !== 1) {
        alert('管理端仅供超级管理员和管理员使用')
        localStorage.clear()
        next('/login')
        return
      }
    }
    if (to.meta.roles) {
      const role = parseInt(localStorage.getItem('role') || '2')
      if (!to.meta.roles.includes(role)) {
        next('/')
        return
      }
    }
    next()
  }
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 管理后台` : '管理后台'
})

export default router
