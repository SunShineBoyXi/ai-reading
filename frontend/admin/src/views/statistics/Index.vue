<template>
  <div class="statistics">
    <h2>数据统计</h2>

    <!-- 概览卡片 -->
    <div class="overview-cards">
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-label">今日活跃学生</div>
          <div class="stat-value">{{ overview.today_active_students }}</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-label">今日活跃教师</div>
          <div class="stat-value">{{ overview.today_active_teachers }}</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-label">今日新增学生</div>
          <div class="stat-value">{{ overview.today_new_students }}</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-label">今日答题次数</div>
          <div class="stat-value">{{ overview.today_answers }}</div>
        </div>
      </el-card>
      <el-card class="stat-card">
        <div class="stat-content">
          <div class="stat-label">今日AI对话</div>
          <div class="stat-value">{{ overview.today_chats }}</div>
        </div>
      </el-card>
    </div>

    <!-- 日活统计 -->
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>日活统计</span>
          <el-radio-group v-model="dailyActiveDays" @change="loadDailyActive">
            <el-radio-button :label="7">近7天</el-radio-button>
            <el-radio-button :label="30">近30天</el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <div ref="dailyActiveChart" style="height: 400px"></div>
    </el-card>

    <!-- 答题统计 -->
    <el-card class="chart-card">
      <template #header>
        <div class="card-header">
          <span>答题统计</span>
          <el-radio-group v-model="answerRateDays" @change="loadAnswerRate">
            <el-radio-button :label="7">近7天</el-radio-button>
            <el-radio-button :label="30">近30天</el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <div ref="answerRateChart" style="height: 400px"></div>
    </el-card>

    <!-- 答题记录列表 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>答题记录</span>
          <div class="filters">
            <el-input
              v-model="filters.student_name"
              placeholder="学生姓名"
              clearable
              style="width: 150px; margin-right: 10px"
              @change="loadAnswerRecords"
            />
            <el-select
              v-model="filters.is_correct"
              placeholder="正确/错误"
              clearable
              style="width: 120px; margin-right: 10px"
              @change="loadAnswerRecords"
            >
              <el-option label="正确" :value="true" />
              <el-option label="错误" :value="false" />
            </el-select>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              @change="handleDateChange"
              style="width: 240px"
            />
          </div>
        </div>
      </template>
      <el-table :data="answerRecords" v-loading="recordsLoading" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="student_name" label="学生姓名" width="120" />
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column prop="class_name" label="班级" width="120" />
        <el-table-column prop="question_title" label="题目" min-width="200" show-overflow-tooltip />
        <el-table-column label="是否正确" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_correct ? 'success' : 'danger'">
              {{ row.is_correct ? '正确' : '错误' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="score" label="得分" width="80" />
        <el-table-column prop="time_spent" label="用时(秒)" width="100" />
        <el-table-column prop="answer_time" label="答题时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.answer_time) }}
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="loadAnswerRecords"
        @size-change="loadAnswerRecords"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'
import * as echarts from 'echarts'

const overview = reactive({
  today_active_students: 0,
  today_active_teachers: 0,
  today_new_students: 0,
  today_answers: 0,
  today_chats: 0
})

const dailyActiveDays = ref(7)
const answerRateDays = ref(7)
const dailyActiveChart = ref(null)
const answerRateChart = ref(null)
let dailyActiveChartInstance = null
let answerRateChartInstance = null

const recordsLoading = ref(false)
const answerRecords = ref([])
const dateRange = ref([])

const filters = reactive({
  student_name: '',
  is_correct: null,
  start_date: null,
  end_date: null
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const loadOverview = async () => {
  try {
    const { data } = await axios.get('/api/statistics/overview')
    Object.assign(overview, data)
  } catch (error) {
    ElMessage.error('加载概览失败：' + (error.response?.data?.detail || error.message))
  }
}

const loadDailyActive = async () => {
  try {
    const { data } = await axios.get('/api/statistics/daily-active', {
      params: { days: dailyActiveDays.value }
    })
    
    await nextTick()
    if (!dailyActiveChartInstance) {
      dailyActiveChartInstance = echarts.init(dailyActiveChart.value)
    }
    
    const dates = data.data.map(item => item.date)
    const studentCounts = data.data.map(item => item.student_count)
    const teacherCounts = data.data.map(item => item.teacher_count)
    
    dailyActiveChartInstance.setOption({
      title: { text: '日活趋势' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['学生', '教师'] },
      xAxis: { type: 'category', data: dates },
      yAxis: { type: 'value' },
      series: [
        { name: '学生', type: 'line', data: studentCounts, smooth: true },
        { name: '教师', type: 'line', data: teacherCounts, smooth: true }
      ]
    })
  } catch (error) {
    ElMessage.error('加载日活统计失败：' + (error.response?.data?.detail || error.message))
  }
}

const loadAnswerRate = async () => {
  try {
    const { data } = await axios.get('/api/statistics/answer-rate', {
      params: { days: answerRateDays.value }
    })
    
    await nextTick()
    if (!answerRateChartInstance) {
      answerRateChartInstance = echarts.init(answerRateChart.value)
    }
    
    const dates = data.data.map(item => item.date)
    const answerCounts = data.data.map(item => item.answer_count)
    const correctRates = data.data.map(item => item.avg_correct_rate)
    
    answerRateChartInstance.setOption({
      title: { text: '答题趋势' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['答题次数', '平均正确率'] },
      xAxis: { type: 'category', data: dates },
      yAxis: [
        { type: 'value', name: '答题次数' },
        { type: 'value', name: '正确率(%)', max: 100 }
      ],
      series: [
        { name: '答题次数', type: 'bar', data: answerCounts },
        { name: '平均正确率', type: 'line', yAxisIndex: 1, data: correctRates, smooth: true }
      ]
    })
  } catch (error) {
    ElMessage.error('加载答题统计失败：' + (error.response?.data?.detail || error.message))
  }
}

const loadAnswerRecords = async () => {
  recordsLoading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...filters
    }
    const { data } = await axios.get('/api/statistics/answer-records', { params })
    answerRecords.value = data.items
    pagination.total = data.total
  } catch (error) {
    ElMessage.error('加载答题记录失败：' + (error.response?.data?.detail || error.message))
  } finally {
    recordsLoading.value = false
  }
}

const handleDateChange = (dates) => {
  if (dates && dates.length === 2) {
    filters.start_date = dates[0].toISOString()
    filters.end_date = dates[1].toISOString()
  } else {
    filters.start_date = null
    filters.end_date = null
  }
  loadAnswerRecords()
}

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  loadOverview()
  loadDailyActive()
  loadAnswerRate()
  loadAnswerRecords()
})
</script>

<style scoped>
.statistics {
  padding: 20px;
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}

.stat-content {
  padding: 20px;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 10px;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #409eff;
}

.chart-card,
.table-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filters {
  display: flex;
  align-items: center;
}

.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
