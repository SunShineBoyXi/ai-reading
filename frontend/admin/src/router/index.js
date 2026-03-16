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
      { path: 'students', name: 'Students', component: () => import('../views/student/Index.vue'), meta: { title: '学生管理', roles: [0, 1] } },
      { path: 'classes', name: 'Classes', component: () => import('../views/class/Index.vue'), meta: { title: '班级管理', roles: [0, 1] } },
      { path: 'reading', name: 'Reading', component: () => import('../views/reading/Index.vue'), meta: { title: '阅读记录', roles: [0, 1] } },
      { path: 'reading/reports', name: 'ReadingReports', component: () => import('../views/reading/Reports.vue'), meta: { title: '班级报告', roles: [0, 1] } },
      { path: 'chat', name: 'Chat', component: () => import('../views/chat/Index.vue'), meta: { title: '聊天记录', roles: [0, 1] } },
      { path: 'discussion', name: 'Discussion', component: () => import('../views/discussion/Index.vue'), meta: { title: '讨论管理', roles: [0, 1] } },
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
  
  // 1. 检查 token 是否过期
  if (token && isTokenExpired(token)) {
    localStorage.clear()
    if (to.path !== '/login') {
      return next('/login')
    }
  }
  
  // 2. 如果访问登录页且已登录，跳转到首页
  if (to.path === '/login') {
    if (token) {
      return next('/')
    }
    return next()
  }
  
  // 3. 需要认证的页面，检查是否登录
  if (to.meta.requiresAuth && !token) {
    return next('/login')
  }
  
  // 4. 检查角色权限（管理端只允许超管和管理员）
  if (to.meta.requiresAuth) {
    const role = parseInt(localStorage.getItem('role') || '2')
    if (role !== 0 && role !== 1) {
      alert('管理端仅供超级管理员和管理员使用')
      localStorage.clear()
      return next('/login')
    }
    
    // 5. 检查页面级别的角色权限
    if (to.meta.roles && !to.meta.roles.includes(role)) {
      return next('/')
    }
  }
  
  next()
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 管理后台` : '管理后台'
})

export default router
