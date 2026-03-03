<template>
  <div>
    <div class="page-toolbar">
      <div class="toolbar-left">
        <el-input v-model="filters.grade" placeholder="年级" clearable style="width:120px" />
        <el-input v-model="filters.class_name" placeholder="班级" clearable style="width:120px" />
        <el-select v-model="filters.is_read" placeholder="状态" clearable style="width:110px">
          <el-option label="已读" :value="true" />
          <el-option label="未读" :value="false" />
        </el-select>
        <el-button type="primary" @click="loadData">搜索</el-button>
      </div>
      <el-button @click="handleBatchRead" :disabled="!selected.length">批量标记已读 ({{ selected.length }})</el-button>
    </div>

    <div class="table-card">
      <el-table :data="list" v-loading="loading" @selection-change="onSelect">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="student_name" label="学生" width="100" />
        <el-table-column prop="student_no" label="学号" width="120" />
        <el-table-column prop="book_name" label="书籍" />
        <el-table-column prop="score" label="评分" width="70" />
        <el-table-column label="报告" min-width="200">
          <template #default="{ row }">
            <span class="report-text">{{ row.report || '暂无报告' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_read ? 'success' : 'info'" size="small">{{ row.is_read ? '已读' : '未读' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleMarkRead(row)" v-if="!row.is_read">标记已读</el-button>
            <el-button size="small" @click="showEdit(row)">修改</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="table-footer">
        <el-pagination
          v-model:current-page="filters.page"
          :page-size="filters.page_size"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="loadData"
        />
      </div>
    </div>

    <el-dialog v-model="editVisible" title="修改报告" width="560px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="评分"><el-input-number v-model="editForm.score" :min="0" :max="100" /></el-form-item>
        <el-form-item label="报告内容"><el-input v-model="editForm.report" type="textarea" :rows="6" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" @click="handleEditSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { searchReports, markRead, batchMarkRead, updateRecord } from '../../api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const selected = ref([])
const editVisible = ref(false)
const filters = reactive({ grade: '', class_name: '', is_read: null, page: 1, page_size: 20 })
const editForm = reactive({ id: null, score: 0, report: '' })

async function loadData() {
  loading.value = true
  try {
    const res = await searchReports(filters)
    list.value = res.items
    total.value = res.total
  } finally { loading.value = false }
}

function onSelect(rows) { selected.value = rows }

async function handleMarkRead(row) {
  await markRead(row.id)
  ElMessage.success('已标记已读')
  loadData()
}

async function handleBatchRead() {
  const ids = selected.value.map(r => r.id)
  await batchMarkRead(ids)
  ElMessage.success(`已标记${ids.length}条为已读`)
  loadData()
}

function showEdit(row) {
  Object.assign(editForm, { id: row.id, score: row.score, report: row.report })
  editVisible.value = true
}

async function handleEditSave() {
  await updateRecord(editForm)
  ElMessage.success('修改成功')
  editVisible.value = false
  loadData()
}

onMounted(loadData)
</script>

<style scoped>
.toolbar-left {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}
.report-text {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  font-size: 13px;
  color: var(--text-regular);
  line-height: 1.5;
}
</style>
