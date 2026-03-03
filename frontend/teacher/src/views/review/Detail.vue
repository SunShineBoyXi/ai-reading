<template>
  <div class="review-detail-page">
    <div v-if="loading" class="loading">加载中...</div>
    
    <div v-else-if="report" class="review-container">
      <div class="review-header">
        <el-button @click="$router.back()">← 返回</el-button>
        <h2>批阅报告</h2>
      </div>

      <div class="student-info">
        <div class="info-item">
          <span class="label">学生：</span>
          <span>{{ report.student_name }}</span>
        </div>
        <div class="info-item">
          <span class="label">学号：</span>
          <span>{{ report.student_no }}</span>
        </div>
        <div class="info-item">
          <span class="label">班级：</span>
          <span>{{ report.grade }} {{ report.class_name }}</span>
        </div>
        <div class="info-item">
          <span class="label">书籍：</span>
          <span>{{ report.book_name }}</span>
        </div>
        <div class="info-item">
          <span class="label">字数：</span>
          <span>{{ report.word_count }}字</span>
        </div>
        <div class="info-item">
          <span class="label">提交时间：</span>
          <span>{{ formatDate(report.submitted_at) }}</span>
        </div>
      </div>

      <div class="report-content">
        <h3>阅读报告内容</h3>
        <div class="content-box markdown-body" v-html="renderMarkdown(report.report)"></div>
      </div>

      <div v-if="report.chat_id" class="chat-history">
        <h3>AI对话记录</h3>
        <el-button size="small" @click="showChat = !showChat">
          {{ showChat ? '收起' : '展开' }}对话记录
        </el-button>
        <div v-if="showChat" class="chat-messages">
          <div v-if="loadingChat" class="loading-chat">加载中...</div>
          <div v-else-if="chatMessages.length === 0" class="empty-chat">暂无对话记录</div>
          <div v-else>
            <div v-for="(msg, i) in chatMessages" :key="i" :class="['chat-msg', msg.role]">
              <div class="msg-role">{{ msg.role === 'user' ? '学生' : 'AI' }}</div>
              <div class="msg-content">{{ msg.content }}</div>
            </div>
          </div>
        </div>
      </div>

      <div class="review-form">
        <h3>批阅</h3>
        <el-form :model="reviewForm" label-width="80px">
          <el-form-item label="评分" required>
            <el-input-number 
              v-model="reviewForm.score" 
              :min="0" 
              :max="100" 
              :step="1"
              placeholder="0-100分"
            />
            <span style="margin-left: 10px; color: #999;">分</span>
          </el-form-item>
          <el-form-item label="评语">
            <el-input 
              v-model="reviewForm.comment" 
              type="textarea" 
              :rows="6"
              placeholder="请输入评语..."
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="submitReview" :loading="submitting">
              提交批阅
            </el-button>
            <el-button @click="$router.back()">取消</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { marked } from 'marked'
import DOMPurify from 'dompurify'
import { getReportDetail, reviewReport, getChatMessages } from '../../api'

const route = useRoute()
const router = useRouter()

const report = ref(null)
const loading = ref(false)
const submitting = ref(false)

const showChat = ref(false)
const loadingChat = ref(false)
const chatMessages = ref([])

const reviewForm = reactive({
  score: 0,
  comment: '',
})

marked.setOptions({ breaks: true, gfm: true })

function renderMarkdown(text) {
  return DOMPurify.sanitize(marked.parse(text || ''))
}

async function loadReport() {
  loading.value = true
  try {
    const res = await getReportDetail(route.params.id)
    report.value = res
    
    // 如果已批阅，显示批阅信息
    if (res.status === 2) {
      reviewForm.score = res.score
      reviewForm.comment = res.comment
    }
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
    router.back()
  } finally {
    loading.value = false
  }
}

async function loadChatMessages() {
  if (!report.value?.chat_id || chatMessages.value.length > 0) return
  
  loadingChat.value = true
  try {
    const res = await getChatMessages(report.value.chat_id)
    chatMessages.value = res
  } catch (error) {
    ElMessage.error('加载对话记录失败')
  } finally {
    loadingChat.value = false
  }
}

async function submitReview() {
  if (reviewForm.score < 0 || reviewForm.score > 100) {
    ElMessage.warning('评分必须在0-100之间')
    return
  }

  submitting.value = true
  try {
    await reviewReport(route.params.id, {
      score: reviewForm.score,
      comment: reviewForm.comment,
    })
    ElMessage.success('批阅成功')
    router.back()
  } catch (error) {
    ElMessage.error('批阅失败：' + (error.response?.data?.detail || error.message))
  } finally {
    submitting.value = false
  }
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

onMounted(() => {
  loadReport()
})

// 监听展开对话记录
const unwatchShowChat = () => {
  if (showChat.value) {
    loadChatMessages()
  }
}
</script>

<style scoped>
.review-detail-page {
  padding: 20px;
}

.loading {
  text-align: center;
  padding: 60px 0;
  color: #999;
}

.review-container {
  max-width: 1000px;
  margin: 0 auto;
}

.review-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.review-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.student-info {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.info-item {
  font-size: 14px;
}

.info-item .label {
  color: #999;
  font-weight: 500;
}

.report-content {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
}

.report-content h3 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 16px;
}

.content-box {
  padding: 16px;
  background: #f9f9f9;
  border-radius: 6px;
  line-height: 1.8;
  color: #333;
}

.chat-history {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
}

.chat-history h3 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 12px;
}

.chat-messages {
  margin-top: 16px;
  max-height: 400px;
  overflow-y: auto;
  padding: 12px;
  background: #f9f9f9;
  border-radius: 6px;
}

.loading-chat, .empty-chat {
  text-align: center;
  padding: 20px;
  color: #999;
}

.chat-msg {
  margin-bottom: 16px;
  padding: 12px;
  background: #fff;
  border-radius: 6px;
}

.chat-msg.user {
  border-left: 3px solid #2d6a4f;
}

.chat-msg.assistant {
  border-left: 3px solid #7c3aed;
}

.msg-role {
  font-size: 12px;
  font-weight: 600;
  color: #666;
  margin-bottom: 6px;
}

.msg-content {
  font-size: 14px;
  color: #333;
  line-height: 1.6;
}

.review-form {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
}

.review-form h3 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 16px;
}

.markdown-body {
  font-size: 14px;
}

.markdown-body h1,
.markdown-body h2,
.markdown-body h3 {
  margin-top: 24px;
  margin-bottom: 16px;
  font-weight: 600;
  line-height: 1.25;
}

.markdown-body h1 {
  font-size: 2em;
  border-bottom: 1px solid #eee;
  padding-bottom: 0.3em;
}

.markdown-body h2 {
  font-size: 1.5em;
  border-bottom: 1px solid #eee;
  padding-bottom: 0.3em;
}

.markdown-body h3 {
  font-size: 1.25em;
}

.markdown-body p {
  margin-bottom: 16px;
}

.markdown-body ul,
.markdown-body ol {
  padding-left: 2em;
  margin-bottom: 16px;
}

.markdown-body li {
  margin-bottom: 8px;
}
</style>
