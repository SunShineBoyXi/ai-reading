import api from '../utils/request'

// 登录
export const studentLogin = (data) => api.post('/srms/student/login', data)

// AI对话 (SSE)
export function chatSSE(message, chatId, appId, onMessage, onDone, messages, onError) {
  const ctrl = new AbortController()
  const body = { message, chat_id: chatId, app_id: appId }
  if (messages && messages.length) {
    body.history = messages
  }
  const headers = { 'Content-Type': 'application/json' }
  const token = localStorage.getItem('student_token')
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }
  fetch('/api/chat', {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
    signal: ctrl.signal,
  }).then(async (res) => {
    if (!res.ok) {
      onError?.(`请求失败 (${res.status})`)
      return
    }
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop()
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6).trim()
          if (data === '[DONE]') {
            onDone?.()
            return
          }
          try {
            const parsed = JSON.parse(data)
            const content = parsed.choices?.[0]?.delta?.content
            if (content) onMessage(content)
          } catch {}
        }
      }
    }
    onDone?.()
  }).catch((err) => {
    if (err.name !== 'AbortError') {
      onError?.(err.message || '网络连接失败')
    }
    onDone?.()
  })
  return ctrl
}

// 聊天记录
export const addChat = (data) => api.post('/srms/student-chat/add', data)
export const getChatsByStudent = (studentId, appId) =>
  api.get('/srms/student-chat/by-student', { params: { student_id: studentId, app_id: appId } })
export const getChatMessages = (chatId) =>
  api.get('/srms/student-chat/messages', { params: { chat_id: chatId } })

// 排行
export const getStudentRanking = (limit) => api.get('/api/student-ranking', { params: { limit } })
export const getUsageRanking = (limit) => api.get('/api/usage-ranking', { params: { limit } })

// 讨论
export const createDiscussion = (data) => api.post('/srms/discussions/', data)
export const listDiscussions = (params) => api.get('/srms/discussions/', { params })
export const getDiscussion = (id) => api.get(`/srms/discussions/${id}`)
export const getMessages = (id, params) => api.get(`/srms/discussions/${id}/messages`, { params })
export const sendMessage = (id, data, senderId) =>
  api.post(`/srms/discussions/${id}/messages?sender_id=${senderId}`, data)
export const verifyAccess = (id, code) => api.post(`/srms/discussions/${id}/verify`, { access_code: code })

// 报告管理
export const generateReport = (chatId, bookName, studentId, appId) =>
  api.post('/api/reports/generate', { chat_id: chatId, book_name: bookName, student_id: studentId, app_id: appId })
export const getMyReports = (studentId, status, page, pageSize) =>
  api.get('/api/reports/my-reports', { params: { student_id: studentId, status, page, page_size: pageSize } })
export const getReportDetail = (recordId, studentId) =>
  api.get(`/api/reports/${recordId}`, { params: { student_id: studentId } })
export const updateReport = (recordId, data, studentId) =>
  api.put(`/api/reports/${recordId}`, { ...data, student_id: studentId })
export const submitReportApi = (recordId, studentId) =>
  api.post(`/api/reports/${recordId}/submit`, { student_id: studentId })

// 阅读任务
export const getMyTasks = (studentId) =>
  api.get('/api/reading-tasks/my-tasks', { params: { student_id: studentId } })
