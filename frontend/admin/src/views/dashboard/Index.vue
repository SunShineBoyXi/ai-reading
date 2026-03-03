<template>
  <div>
    <div class="stats-grid">
      <div class="stat-card" v-for="(item, i) in statItems" :key="i">
        <div class="stat-accent" :style="{ background: item.color }"></div>
        <div class="stat-icon" :style="{ background: item.bg }">{{ item.short }}</div>
        <div class="stat-body">
          <div class="stat-value">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </div>
      </div>
    </div>

    <el-row :gutter="24" style="margin-top:var(--space-2xl)">
      <el-col :span="12" :xs="24">
        <div class="panel chart-panel">
          <div class="panel-header">
            <div class="panel-title-group">
              <h3>各年级阅读量</h3>
            </div>
          </div>
          <div ref="gradeChartRef" class="chart-box"></div>
        </div>
      </el-col>
      <el-col :span="12" :xs="24">
        <div class="panel chart-panel">
          <div class="panel-header">
            <div class="panel-title-group">
              <h3>近30天阅读趋势</h3>
            </div>
          </div>
          <div ref="trendChartRef" class="chart-box"></div>
          <div v-if="trendLoadFailed" class="chart-tip">趋势数据加载失败，请稍后重试。</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="24" style="margin-top:var(--space-xl)">
      <el-col :span="12" :xs="24">
        <div class="panel chart-panel">
          <div class="panel-header">
            <div class="panel-title-group">
              <h3>智能体使用占比</h3>
            </div>
          </div>
          <div ref="agentChartRef" class="chart-box"></div>
          <div v-if="agentLoadFailed" class="chart-tip">智能体占比数据加载失败，请稍后重试。</div>
        </div>
      </el-col>
      <el-col :span="12" :xs="24">
        <div class="panel">
          <div class="panel-header">
            <div class="panel-title-group">
              <h3>阅读排行榜</h3>
            </div>
          </div>
          <el-table :data="ranking" size="small" max-height="380" class="panel-table">
            <el-table-column prop="rank" label="排名" width="56">
              <template #default="{ row }">
                <span :class="['rank-num', { top: row.rank <= 3 }]">{{ row.rank }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="name" label="姓名" />
            <el-table-column prop="class_name" label="班级" />
            <el-table-column prop="record_count" label="阅读数" width="72" />
            <el-table-column prop="total_score" label="总分" width="72" />
          </el-table>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="24" style="margin-top:var(--space-xl)">
      <el-col :span="24">
        <div class="panel">
          <div class="panel-header">
            <div class="panel-title-group">
              <h3>书籍评分排行</h3>
            </div>
          </div>
          <el-table :data="bookScores" size="small" max-height="380" class="panel-table">
            <el-table-column type="index" label="#" width="50" />
            <el-table-column prop="book_name" label="书名" />
            <el-table-column prop="avg_score" label="平均分" width="72" />
            <el-table-column prop="count" label="阅读次数" width="80" />
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import {
  getStudentStats,
  getStudentRanking,
  getBookScores,
  getReadingByGrade,
  getReadingTrend30d,
  getAgentUsageRatio,
} from '../../api'

const stats = ref({ total_students: 0, total_classes: 0, total_grades: 0, total_records: 0 })
const ranking = ref([])
const bookScores = ref([])

const trendLoadFailed = ref(false)
const agentLoadFailed = ref(false)

const gradeChartRef = ref(null)
const trendChartRef = ref(null)
const agentChartRef = ref(null)

let gradeChart = null
let trendChart = null
let agentChart = null

const statItems = computed(() => [
  { label: '学生总数', value: stats.value.total_students, short: '学', bg: 'var(--primary-lighter)', color: 'var(--primary)' },
  { label: '班级总数', value: stats.value.total_classes, short: '班', bg: 'var(--success-light)', color: 'var(--success)' },
  { label: '年级总数', value: stats.value.total_grades, short: '级', bg: 'var(--warning-light)', color: 'var(--warning)' },
  { label: '阅读记录', value: stats.value.total_records, short: '阅', bg: 'var(--accent-lighter)', color: 'var(--accent)' },
])

const buildLast30Days = () => {
  const days = []
  const now = new Date()
  for (let i = 29; i >= 0; i--) {
    const d = new Date(now)
    d.setDate(now.getDate() - i)
    const year = d.getFullYear()
    const month = `${d.getMonth() + 1}`.padStart(2, '0')
    const date = `${d.getDate()}`.padStart(2, '0')
    days.push({ key: `${year}-${month}-${date}`, label: `${month}-${date}` })
  }
  return days
}

const normalizeDateKey = (raw) => {
  if (!raw) return ''
  const str = String(raw)
  if (/^\d{4}-\d{2}-\d{2}$/.test(str)) return str
  const dt = new Date(str)
  if (Number.isNaN(dt.getTime())) return ''
  const year = dt.getFullYear()
  const month = `${dt.getMonth() + 1}`.padStart(2, '0')
  const date = `${dt.getDate()}`.padStart(2, '0')
  return `${year}-${month}-${date}`
}

const renderGradeChart = (rows = []) => {
  if (!gradeChart) return
  const list = Array.isArray(rows) ? rows : []
  gradeChart.setOption({
    color: ['#4f6ef7'],
    tooltip: { trigger: 'axis' },
    grid: { left: 32, right: 16, top: 16, bottom: 28, containLabel: true },
    xAxis: {
      type: 'category',
      data: list.map((it) => it.grade || '-'),
      axisLine: { lineStyle: { color: '#dcdfe6' } },
      axisLabel: { color: '#606266' },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#ebeef5' } },
      axisLabel: { color: '#909399' },
    },
    series: [
      {
        type: 'bar',
        barWidth: 26,
        data: list.map((it) => Number(it.count) || 0),
        itemStyle: { borderRadius: [4, 4, 0, 0] },
      },
    ],
  })
}

const renderTrendChart = (seriesData = []) => {
  if (!trendChart) return
  trendChart.setOption({
    color: ['#2f8f83'],
    tooltip: { trigger: 'axis' },
    grid: { left: 32, right: 16, top: 16, bottom: 28, containLabel: true },
    xAxis: {
      type: 'category',
      data: buildLast30Days().map((it) => it.label),
      axisLine: { lineStyle: { color: '#dcdfe6' } },
      axisLabel: { color: '#606266', interval: 4 },
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#ebeef5' } },
      axisLabel: { color: '#909399' },
    },
    series: [
      {
        type: 'line',
        smooth: true,
        symbolSize: 5,
        areaStyle: { opacity: 0.08 },
        lineStyle: { width: 2 },
        data: seriesData,
      },
    ],
  })
}

const renderAgentChart = (rows = []) => {
  if (!agentChart) return
  const total = rows.reduce((acc, it) => acc + (Number(it.value) || 0), 0)
  agentChart.setOption({
    color: ['#4f6ef7', '#2f8f83', '#909399', '#c0c4cc', '#7b8db0'],
    tooltip: { trigger: 'item' },
    legend: {
      orient: 'vertical',
      right: 8,
      top: 'middle',
      textStyle: { color: '#606266' },
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '65%'],
        center: ['35%', '50%'],
        label: { color: '#606266' },
        data: rows,
      },
    ],
    graphic: total
      ? []
      : [
          {
            type: 'text',
            left: '35%',
            top: '48%',
            style: { text: '暂无数据', fill: '#909399', textAlign: 'center' },
          },
        ],
  })
}

const handleResize = () => {
  gradeChart?.resize()
  trendChart?.resize()
  agentChart?.resize()
}

const fetchGradeData = async () => {
  try {
    const gradeData = await getReadingByGrade()
    renderGradeChart(gradeData)
  } catch {
    renderGradeChart([])
  }
}

const fetchTrendData = async () => {
  trendLoadFailed.value = false
  try {
    const trendRes = await getReadingTrend30d()
    const list = Array.isArray(trendRes) ? trendRes : trendRes?.items
    const last30 = buildLast30Days()

    if (!Array.isArray(list) || !list.length) {
      renderTrendChart(new Array(30).fill(0))
      return
    }

    const countByDate = new Map()
    list.forEach((it) => {
      const dateKey = normalizeDateKey(it.date || it.day || it.stat_date)
      if (!dateKey) return
      countByDate.set(dateKey, Number(it.count ?? it.value) || 0)
    })

    const series = last30.map((d) => countByDate.get(d.key) ?? 0)
    renderTrendChart(series)
  } catch {
    trendLoadFailed.value = true
    renderTrendChart([])
  }
}

const fetchAgentData = async () => {
  agentLoadFailed.value = false
  try {
    const agentRes = await getAgentUsageRatio()
    const list = Array.isArray(agentRes) ? agentRes : agentRes?.items
    const chartRows = Array.isArray(list)
      ? list
          .map((it) => ({
            name: it.name || it.app_name || it.app_id || '未知智能体',
            value: Number(it.value ?? it.ratio ?? it.count) || 0,
          }))
          .filter((it) => it.value > 0)
      : []

    renderAgentChart(chartRows)
  } catch {
    agentLoadFailed.value = true
    renderAgentChart([])
  }
}

onMounted(async () => {
  await nextTick()
  gradeChart = gradeChartRef.value ? echarts.init(gradeChartRef.value) : null
  trendChart = trendChartRef.value ? echarts.init(trendChartRef.value) : null
  agentChart = agentChartRef.value ? echarts.init(agentChartRef.value) : null

  window.addEventListener('resize', handleResize)

  try { stats.value = await getStudentStats() } catch {}
  try { ranking.value = await getStudentRanking(10) } catch {}
  try { bookScores.value = await getBookScores(10) } catch {}

  await Promise.all([fetchGradeData(), fetchTrendData(), fetchAgentData()])
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  gradeChart?.dispose()
  trendChart?.dispose()
  agentChart?.dispose()
})
</script>

<style scoped>
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-xl);
}

.stat-card {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
  padding: var(--space-xl) var(--space-2xl);
  background: var(--bg-white);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  transition: all var(--transition);
  position: relative;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}
.stat-card:hover {
  box-shadow: var(--shadow-hover);
  transform: translateY(-2px);
}

.stat-accent {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  border-radius: 0 2px 2px 0;
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  flex-shrink: 0;
}

.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}
.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.panel {
  background: var(--bg-white);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  overflow: hidden;
  margin-bottom: var(--space-xl);
  box-shadow: var(--shadow-sm);
  transition: box-shadow var(--transition);
}
.panel:hover {
  box-shadow: var(--shadow-md);
}
.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-lg) var(--space-xl);
  border-bottom: 1px solid var(--divider);
}
.panel-title-group {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}
.panel-header h3 {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.chart-panel {
  min-height: 360px;
}
.chart-box {
  height: 300px;
  padding: 8px 12px 6px;
}
.chart-tip {
  margin: 0 16px 12px;
  font-size: 12px;
  color: var(--text-secondary);
}

.rank-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}
.rank-num.top {
  background: var(--accent-lighter);
  color: #7a5d16;
  border-radius: var(--radius-xs);
  font-weight: 700;
}

:deep(.panel-table) {
  --el-table-border-color: transparent;
}
:deep(.panel-table th.el-table__cell) {
  background: var(--bg) !important;
  font-weight: 600;
  color: var(--text-primary);
  font-size: 12px;
  padding: 8px 0;
}
:deep(.panel-table td.el-table__cell) {
  font-size: 13px;
  color: var(--text-regular);
  padding: 8px 0;
}
:deep(.panel-table .el-table__row:hover > td.el-table__cell) {
  background: var(--primary-lighter) !important;
}

@media (max-width: 1280px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: var(--space-md);
  }
}
@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
