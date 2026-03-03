import api from '../utils/request'

// 用户
export const login = (data) => api.post('/user/login', data)
export const register = (data) => api.post('/user/register', data)
export const searchUsers = (data) => api.post('/user/search', data)
export const saveUser = (data) => api.post('/user/save', data)
export const deleteUser = (id) => api.delete('/user/action', { params: { user_id: id } })
export const getTeacherClasses = (id) => api.get('/user/teacher_class', { params: { teacher_id: id } })
export const addTeacherClass = (data) => api.post('/user/teacher_class', data)
export const deleteTeacherClass = (id) => api.delete('/user/teacher_class', { params: { class_id: id } })
export const bulkImportUsers = (file) => { const fd = new FormData(); fd.append('file', file); return api.post('/user/bulk_import', fd) }

// 学生
export const searchStudents = (data) => api.post('/srms/student/search', data)
export const saveStudent = (data) => api.post('/srms/student/save', data)
export const updateStudent = (data) => api.put('/srms/student/save', data)
export const deleteStudent = (id) => api.delete('/srms/student/delete', { params: { student_id: id } })
export const importStudents = (file) => { const fd = new FormData(); fd.append('file', file); return api.post('/srms/student/import', fd) }
export const getStudentStats = () => api.get('/srms/student/stats')

// 阅读记录
export const searchRecords = (data) => api.post('/srms/readingreport/search', data)
export const saveRecord = (data) => api.post('/srms/readingreport/save', data)
export const updateRecord = (data) => api.put('/srms/readingreport/save', data)
export const deleteRecord = (id) => api.delete('/srms/readingreport/delete', { params: { record_id: id } })

// 班级报告
export const searchReports = (params) => api.post('/srms/class-reports/search', null, { params })
export const markRead = (id) => api.post('/srms/class-reports/mark-read', null, { params: { record_id: id } })
export const batchMarkRead = (ids) => api.post('/srms/class-reports/batch-mark-read', ids)

// 聊天记录
export const getChatsByStudent = (id, appId) => api.get('/srms/student-chat/by-student', { params: { student_id: id, app_id: appId } })
export const getAdminChats = (params) => api.get('/api/admin/chats', { params })
export const getAdminChatMessages = (chatId) => api.get(`/api/admin/chats/${chatId}/messages`)

// 讨论
export const listDiscussions = (params) => api.get('/srms/discussions/', { params })
export const createDiscussion = (data) => api.post('/srms/discussions/', data)
export const getDiscussion = (id) => api.get(`/srms/discussions/${id}`)
export const updateDiscussion = (id, data) => api.put(`/srms/discussions/${id}`, data)
export const deleteDiscussion = (id) => api.delete(`/srms/discussions/${id}`)
export const togglePin = (id) => api.post(`/srms/discussions/${id}/pin`)
export const getMessages = (id, params) => api.get(`/srms/discussions/${id}/messages`, { params })

// 排行 & 统计
export const getStudentRanking = (limit) => api.get('/api/student-ranking', { params: { limit } })
export const getUsageRanking = (limit) => api.get('/api/usage-ranking', { params: { limit } })
export const getReadingByGrade = () => api.get('/api/stats/reading-by-grade')
export const getReadingTrend30d = () => api.get('/api/stats/reading-trend-30d')
export const getAgentUsageRatio = () => api.get('/api/stats/agent-usage-ratio')
export const getBookScores = (limit) => api.get('/api/stats/book-scores', { params: { limit } })

// 文件
export const uploadFile = (file) => { const fd = new FormData(); fd.append('file', file); return api.post('/api/files/upload', fd) }
export const listFiles = () => api.get('/api/files/list')

// 阅读任务
export const getReadingTasks = (params) => api.get('/api/reading-tasks', { params })
export const createReadingTask = (data) => api.post('/api/reading-tasks', data)
export const updateReadingTask = (id, data) => api.put(`/api/reading-tasks/${id}`, data)
export const deleteReadingTask = (id) => api.delete(`/api/reading-tasks/${id}`)
export const getTaskSubmissions = (id, params) => api.get(`/api/reading-tasks/${id}/submissions`, { params })

// 报告管理（教师端）
export const getPendingReview = (params) => api.get('/api/reports/pending-review', { params })
export const getReportDetail = (id) => api.get(`/api/reports/${id}`)
export const reviewReport = (id, data) => api.post(`/api/reports/${id}/review`, data)
export const getChatMessages = (chatId) => api.get('/srms/student-chat/messages', { params: { chat_id: chatId } })
