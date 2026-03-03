<template>
  <div>
    <!-- 未登录引导条 -->
    <div v-if="!store.isLoggedIn" class="login-bar">
      <span>登录后即可开始你的阅读之旅</span>
      <el-button type="primary" size="small" @click="$router.push('/login')">去登录</el-button>
    </div>

    <section class="section">
      <h2 class="section-title">选择你的阅读伙伴</h2>
      <p class="section-desc">每个智能体都有独特的能力，选一个开始你的阅读之旅</p>
      <div class="agent-grid">
        <div v-for="agent in agents" :key="agent.id" class="agent-card" @click="goChat(agent)">
          <div class="agent-icon-box" :style="{ background: agent.bg }">
            <div v-html="agent.svg" class="agent-svg"></div>
          </div>
          <div class="agent-body">
            <h3>{{ agent.name }}</h3>
            <p>{{ agent.desc }}</p>
          </div>
          <svg class="agent-arrow" width="20" height="20" viewBox="0 0 20 20" fill="none"><path d="M7 4l6 6-6 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
        </div>
      </div>
    </section>

    <section class="section">
      <h2 class="section-title">排行榜</h2>
      <div class="rank-row">
        <div class="rank-card">
          <div class="rank-header">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><path d="M9 1l2.47 5.01L17 6.76l-4 3.9.94 5.5L9 13.77l-4.94 2.39.94-5.5-4-3.9 5.53-.75L9 1z" stroke="#d4a373" stroke-width="1.2" fill="#d4a373" fill-opacity="0.15" stroke-linejoin="round"/></svg>
            <h3>阅读认证排行</h3>
          </div>
          <div class="rank-list" v-if="readingRank.length">
            <div class="rank-item rank-item-header">
              <span class="rank-num">排名</span>
              <span class="rank-name">姓名</span>
              <span class="rank-class">班级</span>
              <span class="rank-val">阅读数</span>
            </div>
            <div v-for="(item, i) in readingRank" :key="i" class="rank-item">
              <span :class="['rank-num', { 'top': i < 3 }]">{{ i + 1 }}</span>
              <span class="rank-name">{{ item.name }}</span>
              <span class="rank-class">{{ item.class_name }}</span>
              <span class="rank-val">{{ item.record_count }}</span>
            </div>
          </div>
          <div v-else class="rank-empty">还没有人上榜，快来成为第一名！</div>
        </div>
        <div class="rank-card">
          <div class="rank-header">
            <svg width="18" height="18" viewBox="0 0 18 18" fill="none"><rect x="1" y="8" width="4" height="9" rx="1" stroke="#2d6a4f" stroke-width="1.2" fill="#2d6a4f" fill-opacity="0.1"/><rect x="7" y="4" width="4" height="13" rx="1" stroke="#2d6a4f" stroke-width="1.2" fill="#2d6a4f" fill-opacity="0.15"/><rect x="13" y="1" width="4" height="16" rx="1" stroke="#2d6a4f" stroke-width="1.2" fill="#2d6a4f" fill-opacity="0.2"/></svg>
            <h3>使用量排行</h3>
          </div>
          <div class="rank-list" v-if="usageRank.length">
            <div class="rank-item rank-item-header">
              <span class="rank-num">排名</span>
              <span class="rank-name">姓名</span>
              <span class="rank-class">班级</span>
              <span class="rank-val">对话数</span>
            </div>
            <div v-for="(item, i) in usageRank" :key="i" class="rank-item">
              <span :class="['rank-num', { 'top': i < 3 }]">{{ i + 1 }}</span>
              <span class="rank-name">{{ item.name }}</span>
              <span class="rank-class">{{ item.class_name }}</span>
              <span class="rank-val">{{ item.chat_count }}</span>
            </div>
          </div>
          <div v-else class="rank-empty">还没有人上榜，快来成为第一名！</div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStudentStore } from '../store/student'
import { getStudentRanking, getUsageRanking } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const store = useStudentStore()
const readingRank = ref([])
const usageRank = ref([])

const agents = [
  {
    id: 'book-buddy', name: '好书童', desc: '你的阅读伙伴，陪你一起探索书中的世界',
    bg: '#edf5f0',
    svg: '<svg width="28" height="28" viewBox="0 0 28 28" fill="none"><path d="M4 6a2 2 0 012-2h5a3 3 0 013 3v17a2 2 0 00-2-2H6a2 2 0 01-2-2V6z" stroke="#2d6a4f" stroke-width="1.5"/><path d="M24 6a2 2 0 00-2-2h-5a3 3 0 00-3 3v17a2 2 0 012-2h6a2 2 0 002-2V6z" stroke="#2d6a4f" stroke-width="1.5"/></svg>'
  },
  {
    id: 'role-creator', name: '好角色', desc: '角色创作助手，帮你塑造生动的人物形象',
    bg: '#f3eeff',
    svg: '<svg width="28" height="28" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="10" r="5" stroke="#7c3aed" stroke-width="1.5"/><path d="M6 24c0-4.4 3.6-8 8-8s8 3.6 8 8" stroke="#7c3aed" stroke-width="1.5" stroke-linecap="round"/></svg>'
  },
  {
    id: 'story-creator', name: '好故事', desc: '故事创作助手，和你一起编织精彩故事',
    bg: '#fdf4ea',
    svg: '<svg width="28" height="28" viewBox="0 0 28 28" fill="none"><path d="M8 4h12a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V6a2 2 0 012-2z" stroke="#b45309" stroke-width="1.5"/><path d="M10 10h8M10 14h6M10 18h4" stroke="#b45309" stroke-width="1.2" stroke-linecap="round"/></svg>'
  },
  {
    id: 'script-creator', name: '好剧本', desc: '剧本创作助手，把故事搬上舞台',
    bg: '#e8f4fd',
    svg: '<svg width="28" height="28" viewBox="0 0 28 28" fill="none"><rect x="4" y="6" width="20" height="16" rx="2" stroke="#0369a1" stroke-width="1.5"/><path d="M11 14l3 2 3-2" stroke="#0369a1" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="10" cy="11" r="1" fill="#0369a1"/><circle cx="18" cy="11" r="1" fill="#0369a1"/></svg>'
  },
  {
    id: 'reading-test', name: '爱阅测评', desc: '阅读评测专家，检验你的阅读成果',
    bg: '#fce7f3',
    svg: '<svg width="28" height="28" viewBox="0 0 28 28" fill="none"><path d="M8 4h12a2 2 0 012 2v16a2 2 0 01-2 2H8a2 2 0 01-2-2V6a2 2 0 012-2z" stroke="#be185d" stroke-width="1.5"/><path d="M10 12l3 3 5-6" stroke="#be185d" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  },
]

function goChat(agent) {
  if (!store.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }
  router.push(`/chat/${agent.id}`)
}

onMounted(async () => {
  try { readingRank.value = await getStudentRanking(10) } catch {}
  try { usageRank.value = await getUsageRanking(10) } catch {}
})
</script>

<style scoped>
.section {
  margin-bottom: 32px;
}
.section-title {
  font-size: 20px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 6px;
}
.section-desc {
  font-size: 14px;
  color: #999;
  margin: 0 0 24px;
}

/* Agent 卡片 */
.agent-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
.agent-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 22px 24px;
  background: #fff;
  border: 1px solid #eee;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
}
.agent-card:hover {
  border-color: #ddd;
  box-shadow: 0 4px 16px rgba(0,0,0,0.05);
  transform: translateY(-2px);
}
.agent-icon-box {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.agent-svg {
  display: flex;
  align-items: center;
  justify-content: center;
}
.agent-body {
  flex: 1;
  min-width: 0;
}
.agent-body h3 {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 4px;
}
.agent-body p {
  font-size: 13px;
  color: #999;
  margin: 0;
  line-height: 1.5;
}
.agent-arrow {
  flex-shrink: 0;
  color: #ddd;
  transition: all 0.2s;
}
.agent-card:hover .agent-arrow {
  color: #2d6a4f;
  transform: translateX(2px);
}

/* 排行榜 */
.rank-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.rank-card {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 12px;
  overflow: hidden;
}
.rank-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px 20px;
  border-bottom: 1px solid #f5f5f5;
}
.rank-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}
.rank-list { padding: 6px 0; }
.rank-item {
  display: flex;
  align-items: center;
  padding: 10px 20px;
  font-size: 13px;
  transition: background 0.1s;
}
.rank-item:hover { background: #faf9f7; }
.rank-num {
  width: 40px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  color: #bbb;
  margin-right: 12px;
  flex-shrink: 0;
  border-radius: 6px;
}
.rank-num.top {
  background: #2d6a4f;
  color: #fff;
}
.rank-name { flex: 1; color: #333; font-weight: 500; }
.rank-class { color: #bbb; font-size: 12px; margin-right: 16px; }
.rank-val { font-weight: 600; color: #2d6a4f; font-size: 14px; }
/* 登录引导条 */
.login-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  background: #f8f9fa;
  border: 1px solid #eee;
  border-radius: 10px;
  margin-bottom: 24px;
  font-size: 14px;
  color: #666;
}

/* 排行榜列标题 */
.rank-item-header {
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 8px;
  margin-bottom: 2px;
}
.rank-item-header .rank-num,
.rank-item-header .rank-name,
.rank-item-header .rank-class,
.rank-item-header .rank-val {
  font-size: 12px;
  font-weight: 600;
  color: #999;
}

.rank-empty {
  padding: 40px 0;
  text-align: center;
  color: #ccc;
  font-size: 13px;
}

@media (max-width: 768px) {
  .agent-grid { grid-template-columns: 1fr; }
  .rank-row { grid-template-columns: 1fr; }
}
</style>
