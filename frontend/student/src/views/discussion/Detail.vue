<template>
  <div>
    <div v-if="discussion" class="detail-card">
      <div class="detail-top">
        <div class="detail-top-left">
          <div class="detail-mode-dot" :style="{ background: modeColor(discussion.mode) }"></div>
          <h2>{{ discussion.title }}</h2>
          <el-tag size="small" :type="modeType(discussion.mode)" effect="light">{{ modeMap[discussion.mode] }}</el-tag>
        </div>
        <a class="back-link" @click="$router.back()">← 返回</a>
      </div>

      <div v-if="discussion.description" class="desc-bar">
        <span class="desc-icon">📋</span>
        <p>{{ discussion.description }}</p>
      </div>

      <div class="messages-area" ref="messagesRef" @scroll="handleScroll">
        <div v-if="loadingMore" class="load-hint">加载更多...</div>
        <div v-if="!hasMore && messages.length" class="load-hint">已加载全部消息</div>
        <div v-for="msg in messages" :key="msg.id" class="msg-item">
          <div class="msg-sender-avatar">{{ (msg.sender_name || '匿')[0] }}</div>
          <div class="msg-item-body">
            <div class="msg-header">
              <strong>{{ msg.sender_name || '匿名' }}</strong>
              <el-tag v-if="msg.stance" size="small" effect="light" style="margin-left:6px">{{ msg.stance }}</el-tag>
              <span class="msg-time">{{ msg.sent_at }}</span>
            </div>
            <div class="msg-body">{{ msg.content }}</div>
          </div>
        </div>
        <div v-if="!messages.length" class="empty-state">
          <span class="empty-state-icon">💬</span>
          <p class="empty-state-text">暂无消息，来发第一条吧</p>
        </div>
      </div>

      <div class="send-area" v-if="store.isLoggedIn">
        <el-select v-if="discussion.mode === 1" v-model="stance" placeholder="选择立场" style="width:120px;margin-right:8px" size="large">
          <el-option label="支持" value="pro" />
          <el-option label="反对" value="con" />
          <el-option label="中立" value="neutral" />
        </el-select>
        <el-select v-if="discussion.mode === 2 && discussion.story_tags?.length" v-model="stance" placeholder="选择标签" style="width:120px;margin-right:8px" size="large">
          <el-option v-for="tag in discussion.story_tags" :key="tag" :label="tag" :value="tag" />
        </el-select>
        <el-input v-model="newMsg" placeholder="输入消息..." @keyup.enter="handleSend" style="flex:1" size="large">
          <template #append>
            <el-button @click="handleSend" type="primary" :disabled="!newMsg.trim()">发送</el-button>
          </template>
        </el-input>
      </div>
      <div v-else class="send-area send-area--guest">
        <el-button type="primary" @click="$router.push('/login')">登录后参与讨论</el-button>
      </div>
    </div>

    <el-dialog v-model="verifyVisible" title="请输入访问码" width="350px" :close-on-click-modal="false">
      <el-input v-model="accessCode" maxlength="4" placeholder="4位数字访问码" @keyup.enter="handleVerify" size="large" />
      <template #footer>
        <el-button @click="$router.back()">取消</el-button>
        <el-button type="primary" @click="handleVerify">验证</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStudentStore } from '../../store/student'
import { getDiscussion, getMessages, sendMessage, verifyAccess } from '../../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const store = useStudentStore()
const discussionId = route.params.id

const modeMap = { 0: '普通', 1: '辩论', 2: '故事' }
const modeType = (m) => ({ 0: '', 1: 'warning', 2: 'success' }[m] || '')
const modeColor = (m) => ({ 0: 'var(--primary)', 1: 'var(--warning)', 2: 'var(--success)' }[m] || 'var(--primary)')

const discussion = ref(null)
const messages = ref([])
const newMsg = ref('')
const stance = ref('')
const messagesRef = ref()
const verifyVisible = ref(false)
const accessCode = ref('')
const msgPage = ref(1)
const msgPageSize = 50
const hasMore = ref(true)
const loadingMore = ref(false)

async function loadDetail() {
  try {
    discussion.value = await getDiscussion(discussionId)
    if (!discussion.value.is_public) {
      verifyVisible.value = true
      return
    }
    await loadMessages()
  } catch {
    router.back()
  }
}

async function loadMessages() {
  msgPage.value = 1
  hasMore.value = true
  const res = await getMessages(discussionId, { page: 1, page_size: msgPageSize })
  messages.value = Array.isArray(res) ? res : (res.items || [])
  if (messages.value.length < msgPageSize) hasMore.value = false
  scrollBottom()
}

async function loadMoreMessages() {
  if (!hasMore.value || loadingMore.value) return
  loadingMore.value = true
  try {
    const el = messagesRef.value
    const prevHeight = el ? el.scrollHeight : 0
    msgPage.value++
    const res = await getMessages(discussionId, { page: msgPage.value, page_size: msgPageSize })
    const items = Array.isArray(res) ? res : (res.items || [])
    if (items.length < msgPageSize) hasMore.value = false
    messages.value = [...items, ...messages.value]
    nextTick(() => {
      if (el) el.scrollTop = el.scrollHeight - prevHeight
    })
  } finally { loadingMore.value = false }
}

function handleScroll() {
  const el = messagesRef.value
  if (!el) return
  if (el.scrollTop <= 50 && hasMore.value && !loadingMore.value) {
    loadMoreMessages()
  }
}

async function handleVerify() {
  try {
    await verifyAccess(discussionId, accessCode.value)
    verifyVisible.value = false
    await loadMessages()
  } catch {}
}

async function handleSend() {
  const text = newMsg.value.trim()
  if (!text) return
  await sendMessage(discussionId, { content: text, msg_type: 'text', stance: stance.value }, store.id)
  newMsg.value = ''
  await loadMessages()
}

function scrollBottom() {
  nextTick(() => {
    if (messagesRef.value) messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  })
}

onMounted(loadDetail)
</script>

<style scoped>
.detail-card {
  background: var(--bg-white);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
  animation: slideUp 0.3s ease;
  box-shadow: var(--shadow-sm);
}

.detail-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-xl) var(--space-2xl);
  border-bottom: 1px solid var(--divider);
}
.detail-top-left {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}
.detail-mode-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.detail-top-left h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
}

.back-link {
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition);
  padding: 4px 10px;
  border-radius: var(--radius-sm);
  flex-shrink: 0;
}
.back-link:hover {
  color: var(--primary);
  background: var(--primary-lighter);
}

.desc-bar {
  display: flex;
  align-items: flex-start;
  gap: var(--space-sm);
  padding: var(--space-lg) var(--space-2xl);
  background: var(--bg);
  border-bottom: 1px solid var(--divider);
}
.desc-icon {
  font-size: 14px;
  line-height: 1.6;
  flex-shrink: 0;
}
.desc-bar p {
  color: var(--text-secondary);
  font-size: 13px;
  line-height: 1.6;
  margin: 0;
}

.messages-area {
  height: 480px;
  overflow-y: auto;
  padding: var(--space-xl) var(--space-2xl);
}

.load-hint {
  text-align: center;
  color: var(--text-secondary);
  font-size: 12px;
  padding: var(--space-sm) 0 var(--space-md);
}

.msg-item {
  display: flex;
  gap: var(--space-md);
  padding: var(--space-md) var(--space-lg);
  background: var(--bg);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-md);
  transition: background var(--transition);
}
.msg-item:hover {
  background: var(--primary-lighter);
}

.msg-sender-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--accent-lighter);
  color: var(--accent);
  font-size: 13px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 1px solid var(--accent-light);
}

.msg-item-body {
  flex: 1;
  min-width: 0;
}

.msg-header {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-bottom: var(--space-xs);
}
.msg-header strong {
  font-size: 13px;
  color: var(--primary);
}
.msg-time {
  margin-left: auto;
  font-size: 12px;
  color: var(--text-secondary);
}
.msg-body {
  font-size: 14px;
  line-height: 1.7;
  color: var(--text-regular);
  white-space: pre-wrap;
  word-break: break-word;
}

.send-area {
  display: flex;
  align-items: center;
  padding: var(--space-lg) var(--space-2xl);
  border-top: 1px solid var(--divider);
  background: var(--bg-white);
}
.send-area--guest {
  justify-content: center;
  padding: var(--space-xl) var(--space-2xl);
}

@media (max-width: 768px) {
  .messages-area {
    height: 360px;
    padding: var(--space-md) var(--space-lg);
  }
  .msg-item {
    padding: var(--space-sm) var(--space-md);
  }
  .detail-top,
  .send-area,
  .desc-bar {
    padding-left: var(--space-lg);
    padding-right: var(--space-lg);
  }
}
</style>
