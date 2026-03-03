<template>
  <div>
    <div class="page-header">
      <h2 class="page-title">对话历史</h2>
      <p class="page-desc">查看你与各个智能体的对话记录</p>
    </div>
    <div class="history-card">
      <el-tabs v-model="activeTab" class="history-tabs">
        <el-tab-pane v-for="agent in agents" :key="agent.id" :label="agent.label" :name="agent.id">
          <div v-if="loading" class="history-loading">
            <span>加载中...</span>
          </div>
          <template v-else-if="chats.length">
            <div class="chat-list">
              <div v-for="chat in chats" :key="chat.chat_id" class="chat-item" @click="openChat(chat)">
                <div class="chat-item-icon" :style="{ background: agent.lightColor }">
                  <span v-html="agent.svg"></span>
                </div>
                <div class="chat-item-info">
                  <div class="chat-item-title">{{ chat.title || '未命名对话' }}</div>
                  <div class="chat-item-time">{{ formatTime(chat.created_at) }}</div>
                </div>
              </div>
            </div>
          </template>
          <div v-else class="history-empty">
            <span class="history-empty-icon" v-html="agent.svg"></span>
            <p>还没有与{{ agent.name }}的对话记录</p>
            <el-button type="primary" size="small" @click="$router.push(`/chat/${agent.id}`)">去对话</el-button>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStudentStore } from '../../store/student'
import { getChatsByStudent } from '../../api'

const router = useRouter()

const store = useStudentStore()
const loading = ref(false)
const chats = ref([])
const activeTab = ref('book-buddy')

const agents = [
  { id: 'book-buddy', label: '好书童', name: '好书童', svg: '<svg width="18" height="18" viewBox="0 0 28 28" fill="none"><path d="M4 6a2 2 0 012-2h5a3 3 0 013 3v17a2 2 0 00-2-2H6a2 2 0 01-2-2V6z" stroke="#2d6a4f" stroke-width="1.5"/><path d="M24 6a2 2 0 00-2-2h-5a3 3 0 00-3 3v17a2 2 0 012-2h6a2 2 0 002-2V6z" stroke="#2d6a4f" stroke-width="1.5"/></svg>', lightColor: 'var(--agent-book-buddy-light)' },
  { id: 'role-creator', label: '好角色', name: '好角色', svg: '<svg width="18" height="18" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="10" r="5" stroke="#7c3aed" stroke-width="1.5"/><path d="M6 24c0-4.4 3.6-8 8-8s8 3.6 8 8" stroke="#7c3aed" stroke-width="1.5" stroke-linecap="round"/></svg>', lightColor: 'var(--agent-role-creator-light)' },
  { id: 'story-creator', label: '好故事', name: '好故事', svg: '<svg width="18" height="18" viewBox="0 0 28 28" fill="none"><path d="M8 4h12a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V6a2 2 0 012-2z" stroke="#b45309" stroke-width="1.5"/><path d="M10 10h8M10 14h6M10 18h4" stroke="#b45309" stroke-width="1.2" stroke-linecap="round"/></svg>', lightColor: 'var(--agent-story-creator-light)' },
  { id: 'script-creator', label: '好剧本', name: '好剧本', svg: '<svg width="18" height="18" viewBox="0 0 28 28" fill="none"><rect x="4" y="6" width="20" height="16" rx="2" stroke="#0369a1" stroke-width="1.5"/><path d="M11 14l3 2 3-2" stroke="#0369a1" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="10" cy="11" r="1" fill="#0369a1"/><circle cx="18" cy="11" r="1" fill="#0369a1"/></svg>', lightColor: 'var(--agent-script-creator-light)' },
  { id: 'reading-test', label: '爱阅测评', name: '爱阅测评', svg: '<svg width="18" height="18" viewBox="0 0 28 28" fill="none"><path d="M8 4h12a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V6a2 2 0 012-2z" stroke="#be185d" stroke-width="1.5"/><path d="M10 12l3 3 5-6" stroke="#be185d" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>', lightColor: 'var(--agent-reading-test-light)' },
]

function formatTime(t) {
  if (!t) return ''
  const d = new Date(t)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

async function loadChats() {
  loading.value = true
  try {
    chats.value = await getChatsByStudent(store.id, activeTab.value)
  } catch {
    chats.value = []
  } finally {
    loading.value = false
  }
}

watch(activeTab, loadChats)
onMounted(loadChats)

function openChat(chat) {
  router.push(`/history/${chat.chat_id}?app_id=${activeTab.value}`)
}
</script>

<style scoped>
.page-header {
  margin-bottom: var(--space-2xl);
}
.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 var(--space-xs);
}
.page-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.history-card {
  background: var(--bg-white);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  box-shadow: var(--shadow-sm);
}

:deep(.history-tabs .el-tabs__item) {
  font-size: 14px;
  font-weight: 500;
  padding: 0 18px;
  transition: all var(--transition);
}
:deep(.history-tabs .el-tabs__item:hover) {
  color: var(--primary);
}
:deep(.history-tabs .el-tabs__item.is-active) {
  color: var(--primary);
  font-weight: 600;
}
:deep(.history-tabs .el-tabs__active-bar) {
  background: var(--primary);
  height: 2px;
}

/* 对话列表卡片式 */
.chat-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.chat-item {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
  padding: var(--space-lg) var(--space-xl);
  border-radius: var(--radius-md);
  border: 1px solid var(--border-light);
  background: var(--bg-white);
  cursor: pointer;
  transition: all var(--transition);
}
.chat-item:hover {
  background: var(--primary-lighter);
  border-color: var(--primary-light);
  box-shadow: var(--shadow-sm);
}

.chat-item-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.chat-item-info {
  flex: 1;
  min-width: 0;
}
.chat-item-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 2px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.chat-item-time {
  font-size: 12px;
  color: var(--text-secondary);
}

/* 空状态 */
.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: var(--space-4xl) 0;
  text-align: center;
}
.history-empty-icon {
  font-size: 40px;
  margin-bottom: var(--space-lg);
  opacity: 0.6;
}
.history-empty p {
  color: var(--text-secondary);
  font-size: 14px;
  margin: 0 0 var(--space-xl);
}

.history-loading {
  display: flex;
  justify-content: center;
  padding: var(--space-4xl) 0;
  color: var(--text-secondary);
  font-size: 14px;
}

@media (max-width: 768px) {
  .history-card {
    padding: var(--space-lg);
  }
  .chat-item {
    padding: var(--space-md) var(--space-lg);
  }
}
</style>
