<template>
  <div>
    <div class="page-toolbar">
      <div class="toolbar-left">
        <el-input v-model="search.keyword" placeholder="搜索讨论标题" clearable style="width:200px" @keyup.enter="loadData" />
        <el-button type="primary" @click="loadData">搜索</el-button>
      </div>
      <el-button type="primary" @click="showCreate">创建讨论</el-button>
    </div>

    <div class="table-card">
      <el-table :data="list" v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="标题">
          <template #default="{ row }">
            <span class="title-cell">
              <span v-if="row.is_pinned" class="pin-icon">[置顶]</span>
              <span>{{ row.title }}</span>
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="creator_name" label="创建者" width="100" />
        <el-table-column prop="grade" label="年级" width="80" />
        <el-table-column prop="class_name" label="班级" width="100" />
        <el-table-column label="模式" width="80">
          <template #default="{ row }">
            <el-tag size="small" :type="modeType(row.mode)">{{ modeMap[row.mode] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="message_count" label="消息数" width="80" />
        <el-table-column label="公开" width="60">
          <template #default="{ row }">
            <span :class="row.is_public ? 'status-yes' : 'status-no'">{{ row.is_public ? '是' : '否' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" @click="handlePin(row)">{{ row.is_pinned ? '取消置顶' : '置顶' }}</el-button>
            <el-popconfirm title="确定删除？" @confirm="handleDelete(row.id)">
              <template #reference><el-button size="small" type="danger">删除</el-button></template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <div class="table-footer">
        <el-pagination
          v-model:current-page="search.page"
          :page-size="search.page_size"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="loadData"
        />
      </div>
    </div>

    <!-- 创建讨论 -->
    <el-dialog v-model="createVisible" title="创建讨论" width="520px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="年级"><el-input v-model="form.grade" /></el-form-item>
        <el-form-item label="班级"><el-input v-model="form.class_name" /></el-form-item>
        <el-form-item label="模式">
          <el-select v-model="form.mode">
            <el-option label="普通讨论" :value="0" />
            <el-option label="辩论模式" :value="1" />
            <el-option label="故事模式" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="公开"><el-switch v-model="form.is_public" /></el-form-item>
        <el-form-item label="访问码" v-if="!form.is_public">
          <el-input v-model="form.access_code" maxlength="4" placeholder="4位数字" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>

    <!-- 讨论详情 -->
    <el-dialog v-model="detailVisible" :title="currentDiscussion?.title" width="680px" top="5vh">
      <div v-if="currentDiscussion" class="detail-info">
        <el-descriptions :column="3" size="small" border>
          <el-descriptions-item label="创建者">{{ currentDiscussion.creator_name }}</el-descriptions-item>
          <el-descriptions-item label="模式">{{ modeMap[currentDiscussion.mode] }}</el-descriptions-item>
          <el-descriptions-item label="消息数">{{ currentDiscussion.message_count }}</el-descriptions-item>
        </el-descriptions>
        <div v-if="currentDiscussion.ai_summary" class="summary">
          <div class="summary-label">AI 总结</div>
          <div class="summary-text">{{ currentDiscussion.ai_summary }}</div>
        </div>
      </div>
      <div class="messages-list">
        <div v-for="msg in messages" :key="msg.id" class="msg-item">
          <div class="msg-avatar">{{ (msg.sender_name || '匿')[0] }}</div>
          <div class="msg-body">
            <div class="msg-head">
              <strong>{{ msg.sender_name || '匿名' }}</strong>
              <el-tag v-if="msg.stance" size="small" effect="plain" class="stance-tag">{{ msg.stance }}</el-tag>
              <span class="msg-time">{{ msg.sent_at }}</span>
            </div>
            <div class="msg-content">{{ msg.content }}</div>
          </div>
        </div>
        <el-empty v-if="!messages.length" description="暂无消息" />
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { listDiscussions, createDiscussion, deleteDiscussion, togglePin, getDiscussion, getMessages } from '../../api'
import { ElMessage } from 'element-plus'

const modeMap = { 0: '普通', 1: '辩论', 2: '故事' }
const modeType = (m) => ({ 0: '', 1: 'warning', 2: 'success' }[m] || '')

const loading = ref(false)
const list = ref([])
const total = ref(0)
const createVisible = ref(false)
const detailVisible = ref(false)
const currentDiscussion = ref(null)
const messages = ref([])
const search = reactive({ keyword: '', page: 1, page_size: 20 })
const form = reactive({ title: '', description: '', grade: '', class_name: '', mode: 0, is_public: true, access_code: '' })

async function loadData() {
  loading.value = true
  try {
    const res = await listDiscussions(search)
    list.value = res.items
    total.value = res.total
  } finally { loading.value = false }
}

function showCreate() {
  Object.assign(form, { title: '', description: '', grade: '', class_name: '', mode: 0, is_public: true, access_code: '' })
  createVisible.value = true
}

async function handleCreate() {
  await createDiscussion(form)
  ElMessage.success('创建成功')
  createVisible.value = false
  loadData()
}

async function handleDelete(id) {
  await deleteDiscussion(id)
  ElMessage.success('删除成功')
  loadData()
}

async function handlePin(row) {
  await togglePin(row.id)
  ElMessage.success(row.is_pinned ? '已取消置顶' : '已置顶')
  loadData()
}

async function viewDetail(row) {
  currentDiscussion.value = await getDiscussion(row.id)
  messages.value = await getMessages(row.id, { page: 1, page_size: 100 })
  detailVisible.value = true
}

onMounted(loadData)
</script>

<style scoped>
.toolbar-left {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}

.title-cell {
  display: flex;
  align-items: center;
  gap: var(--space-xs);
}
.pin-icon {
  font-size: 13px;
  flex-shrink: 0;
}

.status-yes {
  color: var(--success);
  font-weight: 500;
  font-size: 13px;
}
.status-no {
  color: var(--text-secondary);
  font-size: 13px;
}

/* AI 总结 */
.summary {
  margin-top: var(--space-lg);
  padding: var(--space-md) var(--space-lg);
  background: var(--accent-lighter);
  border-radius: var(--radius-md);
  border-left: 3px solid var(--accent);
}
.summary-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--accent);
  margin-bottom: var(--space-xs);
}
.summary-text {
  font-size: 13px;
  color: var(--text-regular);
  line-height: 1.6;
}

/* 消息列表 */
.messages-list {
  max-height: 400px;
  overflow-y: auto;
  margin-top: var(--space-lg);
}

.msg-item {
  display: flex;
  gap: var(--space-md);
  padding: var(--space-md) var(--space-lg);
  border-bottom: 1px solid var(--divider);
  transition: background var(--transition);
}
.msg-item:hover {
  background: var(--bg);
}
.msg-item:last-child {
  border-bottom: none;
}

.msg-avatar {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: var(--primary-lighter);
  color: var(--primary);
  font-size: 12px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 2px;
}

.msg-body {
  flex: 1;
  min-width: 0;
}

.msg-head {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-bottom: var(--space-xs);
}
.msg-head strong {
  color: var(--text-primary);
  font-size: 13px;
}
.stance-tag {
  font-size: 11px !important;
  height: 18px !important;
  line-height: 16px !important;
  padding: 0 5px !important;
}
.msg-time {
  margin-left: auto;
  font-size: 12px;
  color: var(--text-secondary);
  flex-shrink: 0;
}
.msg-content {
  font-size: 14px;
  color: var(--text-regular);
  line-height: 1.6;
}
</style>