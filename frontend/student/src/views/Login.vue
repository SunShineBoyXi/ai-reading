<template>
  <div class="login-page">
    <div class="login-left">
      <div class="left-content">
        <div class="brand-mark">
          <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
            <rect width="48" height="48" rx="12" fill="#2d6a4f" fill-opacity="0.08"/>
            <path d="M14 34V16a2 2 0 012-2h16a2 2 0 012 2v18l-10-5-10 5z" stroke="#2d6a4f" stroke-width="2" stroke-linejoin="round" fill="none"/>
            <path d="M20 20h8M20 24h5" stroke="#2d6a4f" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
        </div>
        <h1>AI 智慧阅读</h1>
        <p class="tagline">让每一次阅读，都成为一场探索</p>
        <div class="features">
          <div class="feature-item">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none"><circle cx="10" cy="10" r="9" stroke="#2d6a4f" stroke-width="1.2"/><path d="M6 10l3 3 5-6" stroke="#2d6a4f" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
            <span>AI 个性化阅读引导</span>
          </div>
          <div class="feature-item">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none"><circle cx="10" cy="10" r="9" stroke="#2d6a4f" stroke-width="1.2"/><path d="M6 10l3 3 5-6" stroke="#2d6a4f" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
            <span>五大智能阅读伙伴</span>
          </div>
          <div class="feature-item">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none"><circle cx="10" cy="10" r="9" stroke="#2d6a4f" stroke-width="1.2"/><path d="M6 10l3 3 5-6" stroke="#2d6a4f" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
            <span>阅读认证与成长记录</span>
          </div>
        </div>
      </div>
    </div>
    <div class="login-right">
      <div class="form-wrap">
        <h2>学生登录</h2>
        <p class="form-desc">输入姓名和学号开始</p>
        <el-form :model="form" :rules="rules" ref="formRef" @keyup.enter="handleLogin">
          <el-form-item prop="name">
            <el-input v-model="form.name" placeholder="姓名" size="large" />
          </el-form-item>
          <el-form-item prop="student_no">
            <el-input v-model="form.student_no" placeholder="学号" size="large" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="loading" @click="handleLogin" size="large" class="login-btn">
              {{ loading ? '登录中...' : '登 录' }}
            </el-button>
          </el-form-item>
        </el-form>
        <div class="form-footer">遇到问题？请联系老师获取帮助</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useStudentStore } from '../store/student'
import { studentLogin } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const store = useStudentStore()
const formRef = ref()
const loading = ref(false)

const form = reactive({ name: '', student_no: '' })
const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  student_no: [{ required: true, message: '请输入学号', trigger: 'blur' }],
}

async function handleLogin() {
  await formRef.value.validate()
  loading.value = true
  try {
    const res = await studentLogin(form)
    store.setStudent(res)
    ElMessage.success('登录成功')
    router.push('/')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
}

/* 左侧品牌区 */
.login-left {
  width: 45%;
  background: #f6f5f2;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px;
}
.left-content {
  max-width: 360px;
}
.brand-mark {
  margin-bottom: 28px;
}
.left-content h1 {
  font-size: 28px;
  font-weight: 800;
  color: #1a1a1a;
  margin: 0 0 10px;
  letter-spacing: 1px;
}
.tagline {
  font-size: 15px;
  color: #888;
  margin: 0 0 40px;
  line-height: 1.6;
}
.features {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: #555;
}

/* 右侧表单区 */
.login-right {
  width: 55%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px;
  background: #fff;
}
.form-wrap {
  width: 100%;
  max-width: 380px;
}
.form-wrap h2 {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 6px;
}
.form-desc {
  font-size: 14px;
  color: #aaa;
  margin: 0 0 32px;
}
.login-btn {
  width: 100%;
  height: 46px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  border-radius: 8px !important;
}
.form-footer {
  text-align: center;
  margin-top: 28px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
  font-size: 13px;
  color: #ccc;
}

@media (max-width: 768px) {
  .login-page { flex-direction: column; }
  .login-left {
    width: 100%;
    padding: 36px 24px;
  }
  .login-right {
    width: 100%;
    padding: 36px 24px;
  }
}
</style>
