<template>
  <div class="login-page">
    <div class="deco-circle deco-1"></div>
    <div class="deco-circle deco-2"></div>
    <div class="login-card">
      <div class="login-brand">
        <div class="brand-icon-wrap">
          <span class="brand-icon">📖</span>
        </div>
        <h2 class="brand-title">AI阅读管理平台</h2>
        <p class="brand-sub">Smart Reading · 让阅读更有温度</p>
      </div>
      <el-form :model="form" :rules="rules" ref="formRef" @keyup.enter="handleLogin">
        <el-form-item prop="username">
          <el-input v-model="form.username" prefix-icon="User" placeholder="请输入账号" size="large" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" prefix-icon="Lock" type="password" placeholder="请输入密码" show-password size="large" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleLogin" size="large" class="login-btn">登 录</el-button>
        </el-form-item>
      </el-form>
      <div class="login-footer">
        <span>© 2026 AI智慧阅读平台</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { login } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)

const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function handleLogin() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }
  
  loading.value = true
  try {
    const res = await login(form)
    userStore.setUser(res)
    ElMessage.success('登录成功')
    // 修复：跳转到 dashboard 而不是根路径
    await router.push('/dashboard')
  } catch (err) {
    console.error('登录失败:', err)
    ElMessage.error(err.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg);
  position: relative;
  overflow: hidden;
}

/* 装饰圆 */
.deco-circle {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}
.deco-1 {
  width: 420px;
  height: 420px;
  background: var(--primary-lighter);
  top: -160px;
  right: -100px;
  opacity: 0.5;
}
.deco-2 {
  width: 320px;
  height: 320px;
  background: var(--accent-lighter);
  bottom: -120px;
  left: -80px;
  opacity: 0.6;
}

.login-card {
  width: 380px;
  padding: 44px 36px 28px;
  background: var(--bg-white);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  position: relative;
  z-index: 1;
  animation: slideUp 0.4s ease;
}

/* 品牌区 */
.login-brand {
  text-align: center;
  margin-bottom: var(--space-3xl);
}
.brand-icon-wrap {
  width: 56px;
  height: 56px;
  margin: 0 auto var(--space-lg);
  background: var(--primary-lighter);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(45, 106, 79, 0.1);
}
.brand-icon {
  font-size: 28px;
}
.brand-title {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 var(--space-sm);
}
.brand-sub {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
  letter-spacing: 0.5px;
}

/* 登录按钮 */
.login-btn {
  width: 100%;
  height: 42px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 2px;
}

/* 底部 */
.login-footer {
  text-align: center;
  margin-top: var(--space-2xl);
  padding-top: var(--space-lg);
  border-top: 1px solid var(--divider);
}
.login-footer span {
  font-size: 12px;
  color: var(--text-placeholder);
}

@media (max-width: 480px) {
  .login-card {
    width: calc(100% - 32px);
    padding: 36px 24px 24px;
    margin: 0 16px;
  }
  .deco-1 { width: 280px; height: 280px; top: -100px; right: -60px; }
  .deco-2 { width: 200px; height: 200px; bottom: -80px; left: -40px; }
}
</style>
