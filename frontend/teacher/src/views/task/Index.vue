<template>
  <div class="task-page">
    <div class="page-header">
      <h2>阅读任务管理</h2>
      <el-button type="primary" @click="showCreate = true">+ 创建任务</el-button>
    </div>

    <div class="filter-bar">
      <el-select v-model="filters.status" placeholder="任务状态" clearable @change="loadTasks">
        <el-option label="全部" :value="null" />
        <el-option label="进行中" :value="1" />
        <el-option label="已结束" :value="2" />
      </el-select>
      <el-input v-model="filters.grade" placeholder="年级" clearable @change="loadTasks" style="width: 150px" />
      <el-input v-model="filters.class_name" placeholder="班级" clearable @change="loadTasks" style="width: 150px" />
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    
    <div v-else-if="tasks.length === 0" class="empty">
      <p>还没有任务，点击右上角创建第一个任务吧！</p>
    </div>

    <div v-else class="task-list">
      <div v-for="task in tasks" :key="task.id" class="task-card">
        <div class="task-header">
          <h3>{{ task.title }}</h3>
          <el-tag :type="task.status === 1 ? 'success' : 'info'" size="small">
            {{ task.status === 1 ? '进行中' : '已结束' }}
          </el-tag>
        </div>
        
        <div class="task-info">
          <div class="info-item">
            <span class="label">书籍：</span>
            <span>{{ task.book_name }}</span>
          </div>
          <div class="info-item">
            <span class="label">班级：</span>
            <span>{{ task.grade }} {{ task.class_name }}</span>
          </div>
          <div class="info-item">
            <span class="label">截止时间：</span>
            <span>{{ task.deadline ? formatDate(task.deadline) : '无' }}</span>
          </div>
          <div class="info-item">
            <span class="label">字数要求：</span>
            <span>{{ task.min_words }}字以上</span>
          </div>
        </div>

        <div v-if="task.description" class="task-desc">
          {{ task.description }}
        </div>

        <div class="task-stats">
          <span class="stat-item">
            <el-icon><Document /></el-icon>
            已提交：{{ task.submission_count }}
          </span>
          <span class="stat-item">
            <el-icon><Check /></el-icon>
            已批阅：{{ task.reviewed_count }}
          </span>
        </div>

        <div class="task-actions">
          <el-button size="small" @click="viewSubmissions(task)">查看提交</el-button>
          <el-button size="small" @click="editTask(task)">编辑</el-button>
          <el-button size="small" type="danger" plain @click="deleteTask(task)">删除</el-button>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <el-pagination
      v-if="total > pageSize"
      v-model:current-page="page"
      v-model:page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      @current-change="loadTasks"
    />

    <!-- 创建/编辑任务对话框 -->
    <el-dialog v-model="showCreate" :title="editingTask ? '编辑任务' : '创建任务'" width="600px">
      <el-form :model="taskForm" label-width="100px">
        <el-form-item label="任务标题" required>
          <el-input v-model="taskForm.title" placeholder="例如：《西游记》读后感" />
        </el-form-item>
        <el-form-item label="书籍名称" required>
          <el-input v-model="taskForm.book_name" placeholder="例如：西游记" />
        </el-form-item>
        <el-form-item label="年级">
          <el-input v-model="taskForm.grade" placeholder="例如：三年级" />
        </el-form-item>
        <el-form-item label="班级">
          <el-input v-model="taskForm.class_name" placeholder="例如：三年级5班" />
        </el-form-item>
        <el-form-item label="任务描述">
          <el-input v-model="taskForm.description" type="textarea" :rows="4" placeholder="任务要求和说明" />
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker v-model="taskForm.deadline" type="datetime" placeholder="选择截止时间" />
        </el-form-item>
        <el-form-item label="最少字数">
          <el-input-number v-model="taskForm.min_words" :min="0" :step="100" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="saveTask">{{ editingTask ? '保存' : '创建' }}</el-button>
      </template>
    </el-dialog>

    <!-- 查看提交对话框 -->
    <el-dialog v-model="showSubmissions" title="任务提交情况" width="800px">
      <div v-if="currentTask">
        <h3>{{ currentTask.title }}</h3>
        <div v-if="submissions.length === 0" class="empty">还没有学生提交</div>
        <el-table v-else :data="submissions" stripe>
          <el-table-column prop="student_name" label="学生" width="100" />
          <el-table-column prop="student_no" label="学号" width="120" />
          <el-table-column prop="word_count" label="字数" width="80" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === 2 ? 'success' : 'warning'" size="small">
                {{ row.status === 2 ? '已批阅' : '待批阅' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="score" label="得分" width="80">
            <template #default="{ row }">
              {{ row.status === 2 ? row.score : '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="submitted_at" label="提交时间" width="150">
            <template #default="{ row }">
              {{ formatDate(row.submitted_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button size="small" type="primary" link @click="goReview(row.id)">
                {{ row.status === 2 ? '查看' : '批阅' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, Check } from '@element-plus/icons-vue'
import { 
  getReadingTasks, 
  createReadingTask, 
  updateReadingTask, 
  deleteReadingTask,
  getTaskSubmissions 
} from '../../api'

const router = useRouter()

const tasks = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const filters = reactive({
  status: null,
  grade: '',
  class_name: '',
})

const showCreate = ref(false)
const editingTask = ref(null)
const taskForm = reactive({
  title: '',
  book_name: '',
  grade: '',
  class_name: '',
  description: '',
  deadline: null,
  min_words: 500,
})

const showSubmissions = ref(false)
const currentTask = ref(null)
const submissions = ref([])

async function loadTasks() {
  loading.value = true
  try {
    const res = await getReadingTasks({
      ...filters,
      page: page.value,
      page_size: pageSize.value,
    })
    tasks.value = res.items
    total.value = res.total
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

function resetForm() {
  taskForm.title = ''
  taskForm.book_name = ''
  taskForm.grade = ''
  taskForm.class_name = ''
  taskForm.description = ''
  taskForm.deadline = null
  taskForm.min_words = 500
  editingTask.value = null
}

function editTask(task) {
  editingTask.value = task
  taskForm.title = task.title
  taskForm.book_name = task.book_name
  taskForm.grade = task.grade
  taskForm.class_name = task.class_name
  taskForm.description = task.description
  taskForm.deadline = task.deadline ? new Date(task.deadline) : null
  taskForm.min_words = task.min_words
  showCreate.value = true
}

async function saveTask() {
  if (!taskForm.title || !taskForm.book_name) {
    ElMessage.warning('请填写任务标题和书籍名称')
    return
  }

  try {
    const data = {
      title: taskForm.title,
      book_name: taskForm.book_name,
      grade: taskForm.grade,
      class_name: taskForm.class_name,
      description: taskForm.description,
      deadline: taskForm.deadline ? taskForm.deadline.toISOString() : null,
      min_words: taskForm.min_words,
    }

    if (editingTask.value) {
      await updateReadingTask(editingTask.value.id, data)
      ElMessage.success('任务更新成功')
    } else {
      await createReadingTask(data)
      ElMessage.success('任务创建成功')
    }

    showCreate.value = false
    resetForm()
    loadTasks()
  } catch (error) {
    ElMessage.error('操作失败：' + (error.response?.data?.detail || error.message))
  }
}

async function deleteTask(task) {
  try {
    await ElMessageBox.confirm('确定要删除这个任务吗？', '确认删除', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    })

    await deleteReadingTask(task.id)
    ElMessage.success('任务删除成功')
    loadTasks()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败：' + (error.response?.data?.detail || error.message))
    }
  }
}

async function viewSubmissions(task) {
  currentTask.value = task
  showSubmissions.value = true
  
  try {
    const res = await getTaskSubmissions(task.id)
    submissions.value = res.items
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  }
}

function goReview(recordId) {
  router.push(`/review/${recordId}`)
}

function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

onMounted(() => {
  loadTasks()
})
</script>

<style scoped>
.task-page {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.loading, .empty {
  text-align: center;
  padding: 60px 0;
  color: #999;
}

.task-list {
  display: grid;
  gap: 16px;
}

.task-card {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.task-header h3 {
  font-size: 16px;
  font-weight: 600;
  margin: 0;
}

.task-info {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}

.info-item {
  font-size: 14px;
  color: #666;
}

.info-item .label {
  font-weight: 500;
  color: #999;
}

.task-desc {
  padding: 12px;
  background: #f9f9f9;
  border-radius: 6px;
  font-size: 14px;
  color: #666;
  margin-bottom: 12px;
  line-height: 1.6;
}

.task-stats {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #666;
}

.task-actions {
  display: flex;
  gap: 8px;
}
</style>
