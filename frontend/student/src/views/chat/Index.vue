<template>
  <div class="chat-page">
    <div class="chat-container">
      <div class="chat-top">
        <div class="chat-title">
          <div class="chat-icon" v-html="agentInfo.svg"></div>
          <span class="chat-name">{{ agentInfo.name }}</span>
        </div>
        <div class="chat-top-actions">
          <a v-if="chatStarted" class="new-chat-link" @click="resetChat">+ 新对话</a>
          <a class="back-link" @click="$router.back()">← 返回</a>
        </div>
      </div>

      <!-- 引导表单 -->
      <div v-if="!chatStarted" class="guide-section">
        <div class="guide-header">
          <div class="guide-icon" v-html="agentInfo.svg"></div>
          <h3>{{ agentInfo.welcome }}</h3>
          <p>填写以下信息，开始你的{{ agentInfo.name }}之旅</p>
        </div>
        <div class="guide-form">
          <el-form ref="guideFormRef" :model="guideForm" :rules="guideRules" label-width="100px">
            <template v-if="agentId === 'book-buddy'">
              <el-form-item label="学号"><el-input v-model="guideForm.student_no" disabled /></el-form-item>
              <el-form-item label="图书名称" prop="book_name"><el-input v-model="guideForm.book_name" placeholder="请输入图书名称" /></el-form-item>
              <el-form-item label="兴趣角色"><el-input v-model="guideForm.interest_role" placeholder="比如孙悟空、哈利波特" /></el-form-item>
              <el-form-item label="兴趣情节"><el-input v-model="guideForm.interest_plot" placeholder="比如大闹天宫、魔法学校" /></el-form-item>
            </template>
            <template v-else-if="agentId === 'role-creator'">
              <el-form-item label="角色形象" prop="role_image"><el-input v-model="guideForm.role_image" placeholder="比如穿红色铠甲的骑士" /></el-form-item>
              <el-form-item label="角色细节"><el-input v-model="guideForm.role_detail" type="textarea" placeholder="比如勇敢善良，来自一个小村庄" /></el-form-item>
              <el-form-item label="角色画风"><el-input v-model="guideForm.role_style" placeholder="如：卡通、写实" /></el-form-item>
            </template>
            <template v-else-if="agentId === 'story-creator'">
              <el-form-item label="姓名"><el-input v-model="guideForm.name" disabled /></el-form-item>
              <el-form-item label="故事内容" prop="story_content"><el-input v-model="guideForm.story_content" type="textarea" :rows="3" placeholder="你想创作什么故事？" /></el-form-item>
            </template>
            <template v-else-if="agentId === 'script-creator'">
              <el-form-item label="故事内容" prop="story_content"><el-input v-model="guideForm.story_content" type="textarea" :rows="3" placeholder="剧本的故事梗概" /></el-form-item>
              <el-form-item label="剧本长度">
                <el-select v-model="guideForm.script_length">
                  <el-option label="短篇（5分钟）" value="short" />
                  <el-option label="中篇（15分钟）" value="medium" />
                  <el-option label="长篇（30分钟）" value="long" />
                </el-select>
              </el-form-item>
            </template>
            <template v-else-if="agentId === 'reading-test'">
              <el-form-item label="姓名"><el-input v-model="guideForm.name" disabled /></el-form-item>
              <el-form-item label="学号"><el-input v-model="guideForm.student_no" disabled /></el-form-item>
              <el-form-item label="选择书籍" prop="book_name"><el-input v-model="guideForm.book_name" placeholder="请输入书籍名称" /></el-form-item>
            </template>
            <el-form-item>
              <el-button type="primary" @click="startChat" class="start-btn">开始对话</el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>

      <!-- 对话区域 -->
      <div v-else class="messages-area" ref="messagesRef">
        <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">
          <div v-if="msg.role === 'assistant'" class="msg-bubble markdown-body" v-html="renderMarkdown(msg.content)"></div>
          <div v-else class="msg-bubble">{{ msg.content }}</div>
        </div>
        <div v-if="streaming" class="msg assistant">
          <div class="msg-bubble markdown-body"><span v-html="renderMarkdown(streamText)"></span><span class="cursor">|</span></div>
        </div>
      </div>

      <!-- 输入区域 -->
      <div v-if="chatStarted" class="input-area">
        <div class="input-wrapper">
          <el-input
            v-model="inputText"
            type="textarea"
            :autosize="{ minRows: 1, maxRows: 4 }"
            placeholder="输入你想说的话...（Shift+Enter 换行）"
            @keydown.enter.exact.prevent="sendMessage"
            :disabled="streaming"
            resize="none"
          />
          <div class="input-actions">
            <el-button 
              v-if="messages.length >= 5" 
              class="generate-report-btn" 
              @click="handleGenerateReport"
              :disabled="generating"
            >
              {{ generating ? '生成中...' : '📝 生成报告' }}
            </el-button>
            <el-button type="primary" @click="sendMessage" :disabled="streaming || !inputText.trim()">
              {{ streaming ? '思考中...' : '发送' }}
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, nextTick, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStudentStore } from '../../store/student'
import { chatSSE, addChat, getChatMessages, generateReport } from '../../api'
import { v4 as uuidv4 } from 'uuid'
import { ElMessage, ElMessageBox } from 'element-plus'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

// marked 配置
marked.setOptions({ breaks: true, gfm: true })
function renderMarkdown(text) {
  return DOMPurify.sanitize(marked.parse(text || ''))
}

const route = useRoute()
const router = useRouter()
const store = useStudentStore()
// 支持从 /chat/:agentId 和 /history/:chatId?app_id=xxx 两种路由进入
const isHistoryMode = !!route.params.chatId
const agentId = route.params.agentId || route.query.app_id

const agentMap = {
  'book-buddy': { name: '好书童', svg: '<svg width="24" height="24" viewBox="0 0 28 28" fill="none"><path d="M4 6a2 2 0 012-2h5a3 3 0 013 3v17a2 2 0 00-2-2H6a2 2 0 01-2-2V6z" stroke="#2d6a4f" stroke-width="1.5"/><path d="M24 6a2 2 0 00-2-2h-5a3 3 0 00-3 3v17a2 2 0 012-2h6a2 2 0 002-2V6z" stroke="#2d6a4f" stroke-width="1.5"/></svg>', welcome: '嗨，我是好书童！' },
  'role-creator': { name: '好角色', svg: '<svg width="24" height="24" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="10" r="5" stroke="#7c3aed" stroke-width="1.5"/><path d="M6 24c0-4.4 3.6-8 8-8s8 3.6 8 8" stroke="#7c3aed" stroke-width="1.5" stroke-linecap="round"/></svg>', welcome: '来创造一个角色吧！' },
  'story-creator': { name: '好故事', svg: '<svg width="24" height="24" viewBox="0 0 28 28" fill="none"><path d="M8 4h12a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V6a2 2 0 012-2z" stroke="#b45309" stroke-width="1.5"/><path d="M10 10h8M10 14h6M10 18h4" stroke="#b45309" stroke-width="1.2" stroke-linecap="round"/></svg>', welcome: '让我们一起写故事！' },
  'script-creator': { name: '好剧本', svg: '<svg width="24" height="24" viewBox="0 0 28 28" fill="none"><rect x="4" y="6" width="20" height="16" rx="2" stroke="#0369a1" stroke-width="1.5"/><path d="M11 14l3 2 3-2" stroke="#0369a1" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="10" cy="11" r="1" fill="#0369a1"/><circle cx="18" cy="11" r="1" fill="#0369a1"/></svg>', welcome: '准备好写剧本了吗？' },
  'reading-test': { name: '爱阅测评', svg: '<svg width="24" height="24" viewBox="0 0 28 28" fill="none"><path d="M8 4h12a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V6a2 2 0 012-2z" stroke="#be185d" stroke-width="1.5"/><path d="M10 12l3 3 5-6" stroke="#be185d" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>', welcome: '来检验你的阅读成果！' },
}
const agentInfo = agentMap[agentId] || { name: 'AI助手', svg: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="10" stroke="#666" stroke-width="1.5"/></svg>', welcome: '你好！' }

const chatStarted = ref(false)
const messages = ref([])
const inputText = ref('')
const streaming = ref(false)
const streamText = ref('')
const messagesRef = ref()
const chatId = ref('')
const guideFormRef = ref()
const generating = ref(false)

const guideForm = reactive({
  name: store.name,
  student_no: store.studentNo,
  book_name: '',
  interest_role: '',
  interest_plot: '',
  role_image: '',
  role_detail: '',
  role_style: '',
  story_content: '',
  script_length: 'medium',
})

// 表单校验规则
const guideRules = computed(() => {
  const rules = {}
  if (agentId === 'book-buddy') {
    rules.book_name = [{ required: true, message: '请输入图书名称', trigger: 'blur' }]
  } else if (agentId === 'role-creator') {
    rules.role_image = [{ required: true, message: '请描述角色形象', trigger: 'blur' }]
  } else if (agentId === 'story-creator') {
    rules.story_content = [{ required: true, message: '请输入故事内容', trigger: 'blur' }]
  } else if (agentId === 'script-creator') {
    rules.story_content = [{ required: true, message: '请输入故事内容', trigger: 'blur' }]
  } else if (agentId === 'reading-test') {
    rules.book_name = [{ required: true, message: '请输入书籍名称', trigger: 'blur' }]
  }
  return rules
})

// 历史模式：加载历史消息
onMounted(async () => {
  if (isHistoryMode) {
    chatId.value = route.params.chatId
    chatStarted.value = true
    try {
      const data = await getChatMessages(chatId.value)
      if (Array.isArray(data)) {
        messages.value = data.map(m => ({ role: m.role, content: m.content }))
        scrollBottom()
      }
    } catch {
      ElMessage.error('加载对话记录失败')
    }
  }
})

function buildFirstMessage() {
  const parts = []
  if (agentId === 'book-buddy') {
    parts.push(`我是${store.name}，学号${store.studentNo}`)
    parts.push(`我想读《${guideForm.book_name}》`)
    if (guideForm.interest_role) parts.push(`我喜欢的角色是${guideForm.interest_role}`)
    if (guideForm.interest_plot) parts.push(`我感兴趣的情节是${guideForm.interest_plot}`)
  } else if (agentId === 'role-creator') {
    parts.push(`我想创作一个角色`)
    parts.push(`形象：${guideForm.role_image}`)
    parts.push(`细节：${guideForm.role_detail}`)
    parts.push(`画风：${guideForm.role_style}`)
  } else if (agentId === 'story-creator') {
    parts.push(`我是${store.name}，我想创作一个故事`)
    parts.push(`故事内容：${guideForm.story_content}`)
  } else if (agentId === 'script-creator') {
    parts.push(`我想创作一个${guideForm.script_length === 'short' ? '短篇' : guideForm.script_length === 'medium' ? '中篇' : '长篇'}剧本`)
    parts.push(`故事内容：${guideForm.story_content}`)
  } else if (agentId === 'reading-test') {
    parts.push(`我是${store.name}，学号${store.studentNo}`)
    parts.push(`我要测评《${guideForm.book_name}》`)
  }
  return parts.join('。')
}

async function startChat() {
  // 表单校验
  if (guideFormRef.value) {
    try {
      await guideFormRef.value.validate()
    } catch {
      return
    }
  }
  chatId.value = uuidv4()
  chatStarted.value = true
  // 更新 URL，刷新时可恢复对话
  router.replace({ path: `/history/${chatId.value}`, query: { app_id: agentId } })
  try {
    await addChat({ student_id: store.id, chat_id: chatId.value, app_id: agentId, title: agentInfo.name })
  } catch {}
  const firstMsg = buildFirstMessage()
  if (firstMsg) {
    messages.value.push({ role: 'user', content: firstMsg })
    doChat(firstMsg)
  }
}

function resetChat() {
  chatStarted.value = false
  messages.value = []
  inputText.value = ''
  streamText.value = ''
  streaming.value = false
  chatId.value = ''
}

function sendMessage() {
  const text = inputText.value.trim()
  if (!text || streaming.value) return
  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  doChat(text)
}

function doChat(text) {
  streaming.value = true
  streamText.value = ''
  scrollBottom()
  // 构建历史消息数组传给后端
  const historyMessages = messages.value.map(m => ({ role: m.role, content: m.content }))
  chatSSE(text, chatId.value, agentId,
    (chunk) => {
      streamText.value += chunk
      scrollBottom()
    },
    () => {
      if (streamText.value) {
        messages.value.push({ role: 'assistant', content: streamText.value })
      }
      streamText.value = ''
      streaming.value = false
      scrollBottom()
    },
    historyMessages,
    (errMsg) => {
      ElMessage.error(errMsg || '网络连接失败，请检查网络后重试')
    }
  )
}

function scrollBottom() {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

async function handleGenerateReport() {
  // 获取书籍名称
  let bookName = guideForm.book_name
  if (!bookName && agentId === 'book-buddy') {
    ElMessage.warning('无法获取书籍名称')
    return
  }
  if (!bookName) {
    // 如果不是好书童，提示输入书籍名称
    try {
      const result = await ElMessageBox.prompt('请输入书籍名称', '生成阅读报告', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputPattern: /.+/,
        inputErrorMessage: '书籍名称不能为空',
      })
      bookName = result.value
    } catch {
      return
    }
  }

  generating.value = true
  try {
    const res = await generateReport(chatId.value, bookName, store.id, agentId)
    ElMessage.success('报告生成成功！')
    
    // 询问是否跳转到报告页面
    await ElMessageBox.confirm('报告已生成，是否前往查看和编辑？', '提示', {
      confirmButtonText: '前往查看',
      cancelButtonText: '继续对话',
      type: 'success',
    })
    
    router.push('/reports')
  } catch (error) {
    ElMessage.error('生成失败：' + (error.response?.data?.detail || error.message))
  } finally {
    generating.value = false
  }
}
</script>

<style scoped>
.chat-page {
  max-width: 90%;
  width: 100%;
  margin: 0 auto;
}
.chat-container {
  background: #fff;
  border: 1px solid #f0f0f0;
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

/* 顶部 */
.chat-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  border-bottom: 1px solid #f0f0f0;
}
.chat-title {
  display: flex;
  align-items: center;
  gap: 10px;
}
.chat-icon { display: flex; align-items: center; }
.chat-name {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
}
.chat-top-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}
.new-chat-link {
  font-size: 13px;
  color: #2d6a4f;
  cursor: pointer;
  padding: 4px 10px;
  border-radius: 6px;
  font-weight: 500;
}
.new-chat-link:hover { background: #edf5f0; }
.back-link {
  font-size: 13px;
  color: #999;
  cursor: pointer;
  padding: 4px 10px;
  border-radius: 6px;
}
.back-link:hover { color: #1a1a1a; background: #f5f5f5; }

/* 引导区 */
.guide-section {
  padding: 40px 32px;
}
.guide-header {
  text-align: center;
  margin-bottom: 32px;
}
.guide-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 12px;
}
.guide-icon :deep(svg) {
  width: 48px;
  height: 48px;
}
.guide-header h3 {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 6px;
}
.guide-header p {
  font-size: 14px;
  color: #999;
  margin: 0;
}
.guide-form {
  max-width: 480px;
  margin: 0 auto;
}
.start-btn {
  width: 100%;
  height: 44px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  border-radius: 8px !important;
}

/* 消息区域 */
.messages-area {
  flex: 1;
  min-height: 400px;
  max-height: 60vh;
  overflow-y: auto;
  padding: 24px 20px;
}
.msg {
  display: flex;
  margin-bottom: 16px;
}
.msg.user {
  justify-content: flex-end;
}
.msg-bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 10px;
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}
.msg.assistant .msg-bubble {
  background: #f5f5f5;
  color: #333;
}
/* Markdown 样式 */
.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  margin: 12px 0 8px;
  font-weight: 600;
  line-height: 1.4;
}
.markdown-body :deep(h3) { font-size: 15px; }
.markdown-body :deep(p) { margin: 6px 0; }
.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 20px;
  margin: 6px 0;
}
.markdown-body :deep(li) { margin: 3px 0; }
.markdown-body :deep(strong) { font-weight: 600; }
.markdown-body :deep(code) {
  background: #e8e8e8;
  padding: 1px 5px;
  border-radius: 3px;
  font-size: 13px;
}
.markdown-body :deep(pre) {
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 12px 16px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 8px 0;
}
.markdown-body :deep(pre code) {
  background: none;
  padding: 0;
  color: inherit;
}
.markdown-body :deep(hr) {
  border: none;
  border-top: 1px solid #ddd;
  margin: 12px 0;
}
.markdown-body :deep(blockquote) {
  border-left: 3px solid #ddd;
  padding-left: 12px;
  color: #666;
  margin: 8px 0;
}
.msg.user .msg-bubble {
  background: #2d6a4f;
  color: #fff;
}
.cursor {
  animation: blink 1s infinite;
  color: #999;
}
@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

/* 输入区 */
.input-area {
  padding: 16px 20px;
  border-top: 1px solid #f0f0f0;
  background: #fff;
}

.input-wrapper {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.generate-report-btn {
  background: #f59e0b;
  color: #fff;
  border: none;
}

.generate-report-btn:hover {
  background: #d97706;
}

@media (max-width: 768px) {
  .chat-page { margin: 0 -8px; }
  .guide-section { padding: 24px 16px; }
  .messages-area { padding: 16px 12px; }
  .input-area { padding: 12px; }
  .msg-bubble { max-width: 85%; }
}
</style>
