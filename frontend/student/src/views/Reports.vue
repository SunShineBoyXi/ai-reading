<template>
  <div class="reports-page">
    <div class="page-header">
      <h2>我的阅读报告</h2>
      <div class="tabs">
        <span 
          v-for="tab in tabs" 
          :key="tab.value"
          :class="['tab', { active: currentTab === tab.value }]"
          @click="currentTab = tab.value"
        >
          {{ tab.label }}
        </span>
      </div>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    
    <div v-else-if="reports.length === 0" class="empty">
      <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
        <rect x="12" y="8" width="40" height="48" rx="2" stroke="#ddd" stroke-width="2" fill="none"/>
        <line x1="20" y1="20" x2="44" y2="20" stroke="#ddd" stroke-width="2"/>
        <line x1="20" y1="28" x2="44" y2="28" stroke="#ddd" stroke-width="2"/>
        <line x1="20" y1="36" x2="36" y2="36" stroke="#ddd" stroke-width="2"/>
      </svg>
      <p>{{ emptyText }}</p>
    </div>

    <div v-else class="reports-list">
      <div 
        v-for="report in reports" 
        :key="report.id" 
        class="report-card"
        @click="viewReport(report)"
      >
        <div class="report-header">
          <h3>{{ report.book_name }}</h3>
          <span :class="['status', `status-${report.status}`]">
            {{ report.status_text }}
          </span>
        </div>
        
        <div class="report-meta">
          <span class="meta-item">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M8 2v6l4 2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
              <circle cx="8" cy="8" r="6" stroke="currentColor" stroke-width="1.5" fill="none"/>
            </svg>
            {{ formatDate(report.created_at) }}
          </span>
          <span class="meta-item">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M2 4h12M2 8h12M2 12h8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
            </svg>
            {{ report.word_count }}字
          </span>
          <span v-if="report.status === 2" class="meta-item score">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M8 2l1.5 4.5L14 8l-4.5 1.5L8 14l-1.5-4.5L2 8l4.5-1.5L8 2z" fill="#f59e0b"/>
            </svg>
            {{ report.score }}分
          </span>
        </div>

        <div v-if="report.status === 2 && report.comment" class="report-comment">
          <strong>老师评语：</strong>{{ report.comment }}
        </div>

        <div class="report-actions">
          <button v-if="report.status === 0" class="btn-edit" @click.stop="editReport(report)">
            继续编辑
          </button>
          <button v-if="report.status === 0" class="btn-submit" @click.stop="submitReport(report)">
            提交报告
          </button>
          <button class="btn-view" @click.stop="viewReport(report)">
            查看详情
          </button>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div v-if="total > pageSize" class="pagination">
      <button :disabled="page === 1" @click="page--">上一页</button>
      <span>第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页</span>
      <button :disabled="page >= Math.ceil(total / pageSize)" @click="page++">下一页</button>
    </div>

    <!-- 报告详情弹窗 -->
    <el-dialog v-model="showDetail" title="报告详情" width="800px">
      <div v-if="currentReport" class="report-detail">
        <div class="detail-header">
          <h3>{{ currentReport.book_name }}</h3>
          <span :class="['status', `status-${currentReport.status}`]">
            {{ currentReport.status_text }}
          </span>
        </div>
        
        <div class="detail-meta">
          <span>字数：{{ currentReport.word_count }}字</span>
          <span v-if="currentReport.status === 2">得分：{{ currentReport.score }}分</span>
          <span>提交时间：{{ formatDate(currentReport.submitted_at || currentReport.created_at) }}</span>
        </div>

        <div class="detail-content">
          <div v-html="renderMarkdown(currentReport.report)"></div>
        </div>

        <div v-if="currentReport.status === 2 && currentReport.comment" class="detail-comment">
          <h4>老师评语</h4>
          <p>{{ currentReport.comment }}</p>
        </div>
      </div>
    </el-dialog>

    <!-- 编辑报告弹窗 -->
    <el-dialog v-model="showEdit" title="编辑报告" width="800px">
      <div v-if="editingReport" class="report-edit">
        <el-form label-width="80px">
          <el-form-item label="书籍名称">
            <el-input v-model="editingReport.book_name" />
          </el-form-item>
          <el-form-item label="报告内容">
            <el-input 
              v-model="editingReport.report" 
              type="textarea" 
              :rows="15"
              placeholder="请输入阅读报告内容..."
            />
          </el-form-item>
          <el-form-item>
            <span class="word-count">当前字数：{{ editingReport.report.length }}字</span>
          </el-form-item>
        </el-form>
      </div>
      <template #footer>
        <el-button @click="showEdit = false">取消</el-button>
        <el-button type="primary" @click="saveReport">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMyReports, updateReport, submitReportApi } from '../api'
import { marked } from 'marked'

const tabs = [
  { label: '全部', value: null },
  { label: '草稿', value: 0 },
  { label: '已提交', value: 1 },
  { label: '已批阅', value: 2 },
]

const currentTab = ref(null)
const reports = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showDetail = ref(false)
const currentReport = ref(null)

const showEdit = ref(false)
const editingReport = ref(null)

const emptyText = computed(() => {
  if (currentTab.value === 0) return '还没有草稿，去和AI对话生成报告吧！'
  if (currentTab.value === 1) return '还没有提交的报告'
  if (currentTab.value === 2) return '还没有批阅的报告'
  return '还没有报告，去和AI对话生成报告吧！'
})

const studentId = localStorage.getItem('student_id')

async function loadReports() {
  if (!studentId) return
  
  loading.value = true
  try {
    const res = await getMyReports(studentId, currentTab.value, page.value, pageSize.value)
    reports.value = res.items
    total.value = res.total
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

function viewReport(report) {
  currentReport.value = report
  showDetail.value = true
}

function editReport(report) {
  editingReport.value = { ...report }
  showEdit.value = true
}

async function saveReport() {
  if (!editingReport.value.report.trim()) {
    ElMessage.warning('报告内容不能为空')
    return
  }

  try {
    await updateReport(editingReport.value.id, {
      report: editingReport.value.report,
      book_name: editingReport.value.book_name,
    }, studentId)
    ElMessage.success('保存成功')
    showEdit.value = false
    loadReports()
  } catch (error) {
    ElMessage.error('保存失败：' + (error.response?.data?.detail || error.message))
  }
}

async function submitReport(report) {
  if (report.word_count < 100) {
    ElMessage.warning('报告字数不足100字，请继续完善')
    return
  }

  try {
    await ElMessageBox.confirm('确定要提交这份报告吗？提交后将无法修改。', '确认提交', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })

    await submitReportApi(report.id, studentId)
    ElMessage.success('提交成功')
    loadReports()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('提交失败：' + (error.response?.data?.detail || error.message))
    }
  }
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}月${date.getDate()}日 ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`
}

function renderMarkdown(text) {
  return marked(text || '')
}

watch([currentTab, page], () => {
  loadReports()
})

onMounted(() => {
  loadReports()
})
</script>

<style scoped>
.reports-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 24px;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 16px;
}

.tabs {
  display: flex;
  gap: 8px;
  border-bottom: 1px solid #eee;
}

.tab {
  padding: 8px 16px;
  font-size: 14px;
  color: #666;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}

.tab:hover {
  color: #2d6a4f;
}

.tab.active {
  color: #2d6a4f;
  font-weight: 600;
  border-bottom-color: #2d6a4f;
}

.loading, .empty {
  text-align: center;
  padding: 60px 0;
  color: #999;
}

.empty svg {
  margin-bottom: 16px;
}

.reports-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.report-card {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s;
}

.report-card:hover {
  border-color: #ddd;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.report-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.report-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}

.status {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-0 {
  background: #f3f4f6;
  color: #6b7280;
}

.status-1 {
  background: #dbeafe;
  color: #1e40af;
}

.status-2 {
  background: #d1fae5;
  color: #065f46;
}

.report-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: #666;
}

.meta-item.score {
  color: #f59e0b;
  font-weight: 600;
}

.report-comment {
  padding: 12px;
  background: #fef3c7;
  border-radius: 8px;
  font-size: 13px;
  color: #92400e;
  margin-bottom: 12px;
}

.report-comment strong {
  font-weight: 600;
  margin-right: 4px;
}

.report-actions {
  display: flex;
  gap: 8px;
}

.report-actions button {
  padding: 6px 16px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-edit {
  background: #f3f4f6;
  color: #374151;
}

.btn-edit:hover {
  background: #e5e7eb;
}

.btn-submit {
  background: #2d6a4f;
  color: #fff;
}

.btn-submit:hover {
  background: #25594;
}

.btn-view {
  background: #fff;
  color: #2d6a4f;
  border: 1px solid #2d6a4f;
}

.btn-view:hover {
  background: #f0fdf4;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-top: 24px;
}

.pagination button {
  padding: 8px 16px;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: #fff;
  color: #666;
  cursor: pointer;
  transition: all 0.2s;
}

.pagination button:hover:not(:disabled) {
  border-color: #2d6a4f;
  color: #2d6a4f;
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.report-detail, .report-edit {
  padding: 20px 0;
}

.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.detail-header h3 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.detail-meta {
  display: flex;
  gap: 24px;
  margin-bottom: 24px;
  font-size: 14px;
  color: #666;
}

.detail-content {
  line-height: 1.8;
  color: #333;
}

.detail-comment {
  margin-top: 24px;
  padding: 16px;
  background: #fef3c7;
  border-radius: 8px;
}

.detail-comment h4 {
  font-size: 14px;
  font-weight: 600;
  color: #92400e;
  margin: 0 0 8px;
}

.detail-comment p {
  font-size: 14px;
  color: #92400e;
  margin: 0;
  line-height: 1.6;
}

.word-count {
  font-size: 13px;
  color: #666;
}
</style>
