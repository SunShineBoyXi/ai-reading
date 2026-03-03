<template>
  <div class="review-page">
    <div class="page-header">
      <h2>待批阅报告</h2>
    </div>

    <div class="filter-bar">
      <el-input v-model="filters.grade" placeholder="年级" clearable @change="loadReports" style="width: 150px" />
      <el-input v-model="filters.class_name" placeholder="班级" clearable @change="loadReports" style="width: 150px" />
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    
    <div v-else-if="reports.length === 0" class="empty">
      <p>暂无待批阅报告</p>
    </div>

    <el-table v-else :data="reports" stripe>
      <el-table-column prop="student_name" label="学生" width="100" />
      <el-table-column prop="student_no" label="学号" width="120" />
      <el-table-column prop="grade" label="年级" width="100" />
      <el-table-column prop="class_name" label="班级" width="120" />
      <el-table-column prop="book_name" label="书籍" min-width="150" />
      <el-table-column prop="word_count" label="字数" width="80" />
      <el-table-column prop="submitted_at" label="提交时间" width="160">
        <template #default="{ row }">
          {{ formatDate(row.submitted_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button size="small" type="primary" @click="goReview(row.id)">批阅</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination
      v-if="total > pageSize"
      v-model:current-page="page"
      v-model:page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      @current-change="loadReports"
      style="margin-top: 20px"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getPendingReview } from '../../api'

const router = useRouter()

const reports = ref([])
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const filters = reactive({
  grade: '',
  class_name: '',
})

async function loadReports() {
  loading.value = true
  try {
    const res = await getPendingReview({
      ...filters,
      page: page.value,
      page_size: pageSize.value,
    })
    reports.value = res.items
    total.value = res.total
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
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
  loadReports()
})
</script>

<style scoped>
.review-page {
  padding: 20px;
}

.page-header {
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
</style>
