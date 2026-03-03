<template>
  <div class="student-layout">
    <header class="header">
      <div class="header-inner">
        <div class="logo" @click="$router.push('/')">
          <svg class="logo-icon" width="24" height="24" viewBox="0 0 28 28" fill="none"><path d="M4 6a2 2 0 012-2h5a3 3 0 013 3v17a2 2 0 00-2-2H6a2 2 0 01-2-2V6z" stroke="#2d6a4f" stroke-width="1.5"/><path d="M24 6a2 2 0 00-2-2h-5a3 3 0 00-3 3v17a2 2 0 012-2h6a2 2 0 002-2V6z" stroke="#2d6a4f" stroke-width="1.5"/></svg>
          <span class="logo-text">AI 智慧阅读</span>
        </div>
        <nav class="nav">
          <a :class="['nav-link', { active: $route.path === '/home' || $route.path === '/' }]" @click="$router.push('/home')">首页</a>
          <a v-if="store.isLoggedIn" :class="['nav-link', { active: $route.path === '/history' }]" @click="$router.push('/history')">对话历史</a>
          <a v-if="store.isLoggedIn" :class="['nav-link', { active: $route.path === '/reports' }]" @click="$router.push('/reports')">我的报告</a>
          <a :class="['nav-link', { active: $route.path.startsWith('/discussions') }]" @click="$router.push('/discussions')">班级讨论</a>
          <template v-if="store.isLoggedIn">
            <span class="nav-sep"></span>
            <span class="user-name">{{ store.name }}</span>
            <a class="nav-link logout" @click="handleLogout">退出</a>
          </template>
          <a v-else class="nav-link login-link" @click="$router.push('/login')">登录</a>
        </nav>
      </div>
    </header>
    <main class="main">
      <div class="main-inner">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useStudentStore } from '../store/student'

const router = useRouter()
const store = useStudentStore()

function handleLogout() {
  store.logout()
  router.push('/')
}
</script>

<style scoped>
.student-layout {
  min-height: 100vh;
  background: #faf9f7;
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
  position: sticky;
  top: 0;
  z-index: 100;
}
.header-inner {
  max-width: 92%;
  width: 100%;
  margin: 0 auto;
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}
.logo-icon { font-size: 22px; }
.logo-text {
  font-size: 16px;
  font-weight: 700;
  color: #1a1a1a;
}

.nav {
  display: flex;
  align-items: center;
  gap: 4px;
}
.nav-link {
  font-size: 14px;
  font-weight: 500;
  color: #666;
  padding: 6px 14px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s;
  text-decoration: none;
  user-select: none;
}
.nav-link:hover { color: #1a1a1a; background: #f5f5f5; }
.nav-link.active { color: #1a1a1a; font-weight: 600; background: #f5f5f5; }
.nav-link.logout { color: #bbb; font-size: 13px; }
.nav-link.logout:hover { color: #c1121f; background: #fef2f2; }
.nav-link.login-link { color: #2d6a4f; font-weight: 600; }

.nav-sep {
  width: 1px;
  height: 16px;
  background: #eee;
  margin: 0 8px;
}
.user-name {
  font-size: 13px;
  color: #999;
  font-weight: 500;
}

.main {
  flex: 1;
  padding: 32px 24px 48px;
}
.main-inner {
  max-width: 92%;
  width: 100%;
  margin: 0 auto;
}

@media (max-width: 768px) {
  .header-inner { padding: 0 16px; height: 50px; }
  .main { padding: 20px 16px; }
  .nav-link { padding: 6px 10px; font-size: 13px; }
}
</style>
