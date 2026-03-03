<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">班级讨论</h2>
        <p class="page-desc">和同学们一起交流阅读心得</p>
      </div>
      <div class="page-actions">
        <el-input v-model="search.keyword" placeholder="搜索讨论" clearable style="width:180px" @keyup.enter="loadData" />
        <el-button type="primary" @click="loadData">搜索</el-button>

      </div>
    </div>

    <el-row :gutter="16">
      <el-col :span="8" :xs="24" :sm="12" v-for="d in list" :key="d.id">
        <div :class="['disc-card', `disc-mode-${d.mode}`]" @click="goDetail(d)">
          <div class="disc-mode-bar" :style="{ background: modeColor(d.mode) }"></div>
          <div class="disc-header">
            <span class="disc-title-text">{{ d.is_pinned ? '[置顶] ' : '' }}{{ d.title }}</span>
            <el-tag size="small" :type="modeType(d.mode)" effect="light">{{ modeMap[d.mode] }}</el-tag>
          </div>
          <p class="disc-desc">{{ d.description || '暂无描述' }}</p>
          <div class="disc-meta">
            <div class="disc-meta-left">
              <span class="disc-meta-item">创建者: {{ d.creator_name }}</span>
              <span class="disc-meta-item">{{ d.message_count }} 条消息</span>
            </div>
            <el-tag v-if="!d.is_public" size="small" type="warning" effect="light">私有</el-tag>
          </div>
        </div>
      </el-col>
    </el-row>

    <div v-if="!list.length" class="empty-state">
      <span class="empty-state-icon"><svg width="48" height="48" viewBox="0 0 48 48" fill="none"><path d="M8 12a4 4 0 014-4h24a4 4 0 014 4v20a4 4 0 01-4 4H20l-8 6v-6H12a4 4 0 01-4-4V12z" stroke="#ccc" stroke-width="2"/><path d="M16 18h16M16 24h10" stroke="#ccc" stroke-width="1.5" stroke-linecap="round"/></svg></span>
      <p class="empty-state-text">暂无讨论，等待老师创建话题</p>
    </div>

    <el-pagination
      v-if="total > search.page_size"
      style="margin-top:var(--space-2xl);justify-content:center"
      v-model:current-page="search.page"
      :page-size="search.page_size"
      :total="total"
      layout="prev, pager, next"
      @current-change="loadData"
    />


  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listDiscussions } from '../../api'

const router = useRouter()
const list = ref([])
const total = ref(0)
const modeMap = { 0: '普通', 1: '辩论', 2: '故事' }
const modeType = (m) => ({ 0: '', 1: 'warning', 2: 'success' }[m] || '')
const modeColor = (m) => ({ 0: 'var(--primary)', 1: 'var(--warning)', 2: 'var(--success)' }[m] || 'var(--primary)')
const search = reactive({ keyword: '', page: 1, page_size: 12 })

async function loadData() {
  try {
    const res = await listDiscussions(search)
    list.value = res.items
    total.value = res.total
  } catch {}
}

function goDetail(d) {
  router.push(`/discussions/${d.id}`)
}

onMounted(loadData)
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--space-2xl);
}
.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 var(--space-xs);
}
.page-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}
.page-actions {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}
.btn-create {
  background: var(--primary);
  color: #fff;
  border: none;
  font-weight: 500;
}

/* 讨论卡片 */
.disc-card {
  position: relative;
  cursor: pointer;
  margin-bottom: var(--space-lg);
  padding: var(--space-xl);
  padding-left: calc(var(--space-xl) + 4px);
  background: var(--bg-white);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-lg);
  transition: all var(--transition);
  overflow: hidden;
}
.disc-mode-bar {
  position: absolute;
  top: 0;
  left: 0;
  bottom: 0;
  width: 3px;
  border-radius: var(--radius-lg) 0 0 var(--radius-lg);
}
.disc-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-hover);
  border-color: var(--primary-light);
}

.disc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-sm);
}
.disc-title-text {
  font-weight: 600;
  font-size: 15px;
  color: var(--text-primary);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-right: var(--space-sm);
}

.disc-desc {
  color: var(--text-secondary);
  font-size: 13px;
  margin: 0 0 var(--space-md);
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.disc-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: var(--space-sm);
  border-top: 1px solid var(--divider);
}
.disc-meta-left {
  display: flex;
  gap: var(--space-lg);
}
.disc-meta-item {
  font-size: 12px;
  color: var(--text-secondary);
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    gap: var(--space-md);
  }
  .page-actions {
    width: 100%;
  }
}
</style>
