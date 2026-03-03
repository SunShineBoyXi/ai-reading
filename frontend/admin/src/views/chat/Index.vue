<template>
  <div>
    <div class="page-toolbar">
      <div class="toolbar-left">
        <el-input
          v-model="search.student_name"
          placeholder="按学生姓名搜索"
          clearable
          style="width: 200px"
          @keyup.enter="handleSearch"
        />
        <el-button type="primary" @click="handleSearch">搜索</el-button>
      </div>
    </div>

    <div class="table-card">
      <el-table :data="list" v-loading="loading">
        <el-table-column prop="student_name" label="学生姓名" />
        <el-table-column prop="student_no" label="学号" />
        <el-table-column prop="title" label="对话标题" show-overflow-tooltip />
        <el-table-column prop="message_count" label="消息数" width="80" align="center" />
        <el-table-column label="创建时间" width="170">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="table-footer">
        <el-pagination
          v-model:current-page="search.page"
          :page-size="search.page_size"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="loadData"
        />
      </div>
    </div>

    <!-- 聊天详情 Drawer -->
    <el-drawer
      v-model="drawerVisible"
      :title="currentChat?.title || '对话详情'"
      size="640px"
      direction="rtl"
    >
      <div v-if="currentChat" class="chat-meta">
        <el-descriptions :column="2" size="small" border>
          <el-descriptions-item label="学生">{{ currentChat.student_name }}</el-descriptions-item>
          <el-descriptions-item label="学号">{{ currentChat.student_no }}</el-descriptions-item>
          <el-descriptions-item label="消息数">{{ currentChat.message_count }}</el-descriptions-item>
        </el-descriptions>
      </div>
      <div class="chat-messages" v-loading="msgLoading">
        <template v-if="messages.length">
          <div
            v-for="msg in messages"
            :key="msg.id"
            :class="['chat-bubble-wrap', msg.role === 'user' ? 'is-user' : 'is-ai']"
          >
            <div class="chat-avatar">
              <span v-if="msg.role === 'user'">{{ (currentChat?.student_name || '学')[0] }}</span>
              <el-icon v-else :size="16"><Monitor /></el-icon>
            </div>
            <div class="chat-bubble">
              <div class="chat-bubble-role">{{ msg.role === 'user' ? '学生' : 'AI' }}</div>
              <div v-if="msg.role === 'user'" class="chat-bubble-text">{{ msg.content }}</div>
              <div v-else class="chat-bubble-text md-content" v-html="renderMd(msg.content)"></div>
              <div class="chat-bubble-time" v-if="msg.created_at">{{ formatTime(msg.created_at) }}</div>
            </div>
          </div>
        </template>
        <el-empty v-else description="暂无消息记录" />
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getAdminChats, getAdminChatMessages } from '../../api'
import { Monitor } from '@element-plus/icons-vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

marked.setOptions({ breaks: true })
const renderMd = (text) => DOMPurify.sanitize(marked.parse(text || ''))

const loading = ref(false)
const msgLoading = ref(false)
const list = ref([])
const total = ref(0)
const drawerVisible = ref(false)
const currentChat = ref(null)
const messages = ref([])

const search = reactive({
  student_name: '',
  page: 1,
  page_size: 20,
})

function formatTime(t) {
  if (!t) return ''
  const d = new Date(t)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function handleSearch() {
  search.page = 1
  loadData()
}

async function loadData() {
  loading.value = true
  try {
    const params = { page: search.page, page_size: search.page_size }
    if (search.student_name) params.student_name = search.student_name
    const res = await getAdminChats(params)
    list.value = res.items || []
    total.value = res.total || 0
  } finally {
    loading.value = false
  }
}

async function viewDetail(row) {
  currentChat.value = row
  drawerVisible.value = true
  msgLoading.value = true
  try {
    const res = await getAdminChatMessages(row.chat_id)
    messages.value = Array.isArray(res) ? res : (res.data || res.items || [])
  } finally {
    msgLoading.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.toolbar-left {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

/* 聊天详情 meta */
.chat-meta {
  margin-bottom: var(--space-xl);
}

/* 消息列表容器 */
.chat-messages {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
  padding: var(--space-md) 0;
  max-height: calc(100vh - 220px);
  overflow-y: auto;
}

/* 气泡行 */
.chat-bubble-wrap {
  display: flex;
  gap: var(--space-md);
  max-width: 85%;
}
.chat-bubble-wrap.is-user {
  flex-direction: row-reverse;
  align-self: flex-end;
}
.chat-bubble-wrap.is-ai {
  align-self: flex-start;
}

/* 头像 */
.chat-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 13px;
  font-weight: 700;
  margin-top: 2px;
}
.is-ai .chat-avatar {
  background: var(--primary-lighter);
  color: var(--primary);
}
.is-user .chat-avatar {
  background: var(--accent-lighter);
  color: var(--accent);
}

/* 气泡 */
.chat-bubble {
  padding: var(--space-md) var(--space-lg);
  border-radius: var(--radius-lg);
  line-height: 1.6;
  position: relative;
}
.is-ai .chat-bubble {
  background: var(--bg);
  border: 1px solid var(--border-light);
  border-top-left-radius: var(--radius-xs);
}
.is-user .chat-bubble {
  background: var(--primary);
  color: #fff;
  border-top-right-radius: var(--radius-xs);
}

.chat-bubble-role {
  font-size: 11px;
  font-weight: 600;
  margin-bottom: var(--space-xs);
}
.is-ai .chat-bubble-role {
  color: var(--primary);
}
.is-user .chat-bubble-role {
  color: rgba(255, 255, 255, 0.8);
}

.chat-bubble-text {
  font-size: 14px;
  white-space: pre-wrap;
  word-break: break-word;
}
.is-ai .chat-bubble-text {
  color: var(--text-regular);
}

.chat-bubble-time {
  font-size: 11px;
  margin-top: var(--space-xs);
  text-align: right;
}
.is-ai .chat-bubble-time {
  color: var(--text-secondary);
}
.is-user .chat-bubble-time {
  color: rgba(255, 255, 255, 0.6);
}
</style>
