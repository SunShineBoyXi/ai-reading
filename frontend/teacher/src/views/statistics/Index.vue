<template>
  <div class="statistics-page">
    <div class="page-header">
      <h2>数据统计</h2>
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <h3>学生排行榜</h3>
        <div v-if="studentRanking.length === 0" class="empty">暂无数据</div>
        <div v-else class="ranking-list">
          <div v-for="(item, i) in studentRanking" :key="i" class="ranking-item">
            <span class="rank">{{ i + 1 }}</span>
            <span class="name">{{ item.name }}</span>
            <span class="class">{{ item.class_name }}</span>
            <span class="count">{{ item.record_count }}篇</span>
          </div>
        </div>
      </div>

      <div class="stat-card">
        <h3>使用量排行</h3>
        <div v-if="usageRanking.length === 0" class="empty">暂无数据</div>
        <div v-else class="ranking-list">
          <div v-for="(item, i) in usageRanking" :key="i" class="ranking-item">
            <span class="rank">{{ i + 1 }}</span>
            <span class="name">{{ item.name }}</span>
            <span class="class">{{ item.class_name }}</span>
            <span class="count">{{ item.chat_count }}次</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getStudentRanking, getUsageRanking } from '../../api'

const studentRanking = ref([])
const usageRanking = ref([])

async function loadData() {
  try {
    studentRanking.value = await getStudentRanking(20)
    usageRanking.value = await getUsageRanking(20)
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.statistics-page {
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.stat-card {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
}

.stat-card h3 {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 16px;
}

.empty {
  text-align: center;
  padding: 40px 0;
  color: #999;
}

.ranking-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ranking-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  background: #f9f9f9;
  border-radius: 6px;
  font-size: 14px;
}

.rank {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #2d6a4f;
  color: #fff;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.name {
  font-weight: 500;
  color: #333;
}

.class {
  color: #999;
  font-size: 12px;
}

.count {
  margin-left: auto;
  font-weight: 600;
  color: #2d6a4f;
}
</style>
