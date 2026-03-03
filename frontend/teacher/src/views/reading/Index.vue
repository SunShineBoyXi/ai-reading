<template>
  <div>
    <div class="page-toolbar">
      <div class="toolbar-left">
        <el-input v-model="search.book_name" placeholder="书籍名称" clearable style="width:200px" @keyup.enter="loadData" />
        <el-button type="primary" @click="loadData">搜索</el-button>
      </div>
      <el-button type="primary" @click="showDialog()">新增记录</el-button>
    </div>

    <div class="table-card">
      <el-table :data="list" v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="student_name" label="学生" />
        <el-table-column prop="student_no" label="学号" />
        <el-table-column prop="book_name" label="书籍" />
        <el-table-column prop="score" label="评分" width="70" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_read ? 'success' : 'info'" size="small">{{ row.is_read ? '已读' : '未读' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button size="small" @click="showDialog(row)">编辑</el-button>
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑记录' : '新增记录'" width="560px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="学生">
          <el-select v-model="form.student_id" filterable remote reserve-keyword placeholder="输入姓名搜索学生" :remote-method="searchStudentList" :loading="studentLoading" style="width:100%">
            <el-option v-for="s in studentOptions" :key="s.id" :label="`${s.name}（${s.student_no}）`" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="书籍名称"><el-input v-model="form.book_name" /></el-form-item>
        <el-form-item label="评分"><el-input-number v-model="form.score" :min="0" :max="100" /></el-form-item>
        <el-form-item label="阅读报告"><el-input v-model="form.report" type="textarea" :rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { searchRecords, saveRecord, updateRecord, deleteRecord, searchStudents } from '../../api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const search = reactive({ book_name: '', student_id: null, page: 1, page_size: 20 })
const form = reactive({ id: null, student_id: null, book_name: '', report: '', score: 0, chat_id: '' })
const studentOptions = ref([])
const studentLoading = ref(false)

async function searchStudentList(query) {
  if (!query) { studentOptions.value = []; return }
  studentLoading.value = true
  try {
    const res = await searchStudents({ keyword: query, page: 1, page_size: 20 })
    studentOptions.value = res.items || []
  } finally { studentLoading.value = false }
}

async function loadData() {
  loading.value = true
  try {
    const res = await searchRecords(search)
    list.value = res.items
    total.value = res.total
  } finally { loading.value = false }
}

function showDialog(row) {
  if (row) {
    Object.assign(form, row)
  } else {
    Object.assign(form, { id: null, student_id: null, book_name: '', report: '', score: 0, chat_id: '' })
  }
  dialogVisible.value = true
}

async function handleSave() {
  if (form.id) { await updateRecord(form) } else { await saveRecord(form) }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  loadData()
}

async function handleDelete(id) {
  await deleteRecord(id)
  ElMessage.success('删除成功')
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
</style>
