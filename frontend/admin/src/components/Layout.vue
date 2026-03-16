<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">
        <div class="logo-icon-wrap">
          <span class="logo-icon">📖</span>
        </div>
        <div class="logo-text">
          <span class="logo-title">AI阅读管理</span>
          <span class="logo-sub">Smart Reading Admin</span>
        </div>
      </div>
      <el-menu
        :default-active="$route.path"
        router
        background-color="transparent"
        text-color="#a3b5ab"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据概览</span>
        </el-menu-item>
        <el-menu-item index="/users">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/students">
          <el-icon><UserFilled /></el-icon>
          <span>学生管理</span>
        </el-menu-item>
        <el-menu-item index="/classes">
          <el-icon><School /></el-icon>
          <span>班级管理</span>
        </el-menu-item>
        <el-menu-item index="/reading">
          <el-icon><Reading /></el-icon>
          <span>阅读记录</span>
        </el-menu-item>
        <el-menu-item index="/reading/reports">
          <el-icon><Document /></el-icon>
          <span>班级报告</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>聊天记录</span>
        </el-menu-item>
        <el-menu-item index="/discussion">
          <el-icon><ChatLineRound /></el-icon>
          <span>讨论管理</span>
        </el-menu-item>
        <el-menu-item index="/questions">
          <el-icon><QuestionFilled /></el-icon>
          <span>题目管理</span>
        </el-menu-item>
        <el-menu-item index="/statistics">
          <el-icon><TrendCharts /></el-icon>
          <span>数据统计</span>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer">
        <div class="sidebar-version">v1.0</div>
      </div>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <span class="page-title">{{ $route.meta.title }}</span>
        </div>
        <div class="user-info">
          <div class="user-avatar">{{ userStore.name?.charAt(0) || '?' }}</div>
          <div class="user-detail">
            <span class="user-name">{{ userStore.name }}</span>
            <el-tag size="small" :type="roleType" effect="plain" class="role-tag">{{ roleLabel }}</el-tag>
          </div>
          <a class="logout-link" @click="handleLogout" title="退出登录">
            <el-icon :size="16"><SwitchButton /></el-icon>
          </a>
        </div>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'

const router = useRouter()
const userStore = useUserStore()

const roleMap = { 0: '超级管理员', 1: '管理员', 2: '教师', 3: '家长' }
const roleLabel = computed(() => roleMap[userStore.role] || '未知')
const roleType = computed(() => {
  const map = { 0: 'danger', 1: 'warning', 2: '', 3: 'info' }
  return map[userStore.role] || 'info'
})

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout {
  height: 100vh;
}

/* ---- 侧边栏 ---- */
.aside {
  background: var(--sidebar-bg);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  padding: 0 var(--space-lg);
  gap: var(--space-md);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}
.logo-icon-wrap {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  background: rgba(45, 106, 79, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.logo-icon {
  font-size: 18px;
}
.logo-text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
}
.logo-title {
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.5px;
}
.logo-sub {
  color: var(--sidebar-text);
  font-size: 10px;
  letter-spacing: 0.3px;
  opacity: 0.7;
  margin-top: 1px;
}

:deep(.el-menu) {
  border-right: none !important;
  padding: var(--space-sm) var(--space-sm);
  background: transparent !important;
  flex: 1;
}
:deep(.el-menu-item) {
  border-radius: var(--radius-md) !important;
  margin: 2px 0 !important;
  height: 44px !important;
  line-height: 44px !important;
  transition: all var(--transition) !important;
  font-weight: 500 !important;
  font-size: 14px !important;
  padding-left: 16px !important;
}
:deep(.el-menu-item .el-icon) {
  margin-right: var(--space-sm);
  font-size: 17px;
}
:deep(.el-menu-item:hover) {
  background: var(--sidebar-hover) !important;
  color: #fff !important;
}
:deep(.el-menu-item.is-active) {
  background: var(--primary) !important;
  color: #fff !important;
  font-weight: 600 !important;
  box-shadow: 0 2px 8px rgba(45, 106, 79, 0.3);
}

.sidebar-footer {
  padding: var(--space-md) var(--space-lg);
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}
.sidebar-version {
  font-size: 11px;
  color: rgba(163, 181, 171, 0.4);
  text-align: center;
}

/* ---- 顶部栏 ---- */
.header {
  background: var(--bg-white);
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-light);
  padding: 0 var(--space-2xl);
  height: 58px;
  box-shadow: 0 1px 0 rgba(43, 45, 46, 0.03);
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.page-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.user-info {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--primary-lighter);
  color: var(--primary);
  font-weight: 700;
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 2px solid var(--bg);
}

.user-detail {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.user-name {
  font-weight: 500;
  color: var(--text-regular);
  font-size: 14px;
}

.role-tag {
  font-size: 11px !important;
  height: 20px !important;
  line-height: 18px !important;
  padding: 0 6px !important;
}

.logout-link {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition);
}
.logout-link:hover {
  color: var(--danger);
  background: var(--danger-light);
}

/* ---- 内容区 ---- */
.main {
  background: var(--bg);
  padding: var(--space-2xl);
  animation: slideUp 0.25s ease;
  overflow-y: auto;
}
</style>
