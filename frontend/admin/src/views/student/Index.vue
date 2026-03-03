<template>
  <div>
    <div class="page-toolbar">
      <div class="toolbar-left">
        <el-input v-model="search.keyword" placeholder="姓名/学号" clearable style="width:160px" @keyup.enter="loadData" />
        <el-select v-model="search.grade" placeholder="年级筛选" clearable style="width:120px">
          <el-option v-for="g in 9" :key="g" :label="g + '年级'" :value="String(g)" />
        </el-select>
        <el-select v-model="search.class_name" placeholder="班级筛选" clearable style="width:120px">
          <el-option v-for="c in classOptions" :key="c" :label="c" :value="c" />
        </el-select>
        <el-button type="primary" @click="loadData">搜索</el-button>
      </div>
      <div class="toolbar-right">
        <div class="stat-tags">
          <span class="stat-tag"><em>{{ statsData.total_students }}</em> 学生</span>
          <span class="stat-tag"><em>{{ statsData.total_classes }}</em> 班级</span>
          <span class="stat-tag"><em>{{ statsData.total_grades }}</em> 年级</span>
        </div>
        <el-button type="primary" @click="showDialog()">新增学生</el-button>
        <el-upload :show-file-list="false" :before-upload="handleImport" accept=".xlsx,.xls" style="display:inline-block">
          <el-button>批量导入</el-button>
        </el-upload>
      </div>
    </div>

    <div class="table-card">
      <el-table :data="list" v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="student_no" label="学号" />
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="grade" label="年级" />
        <el-table-column prop="class_name" label="班级" />
        <el-table-column prop="reading_count" label="阅读数" width="80" />
        <el-table-column prop="total_score" label="总分" width="80" />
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑学生' : '新增学生'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="学号"><el-input v-model="form.student_no" /></el-form-item>
        <el-form-item label="账号"><el-input v-model="form.account" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="年级"><el-input v-model="form.grade" /></el-form-item>
        <el-form-item label="班级"><el-input v-model="form.class_name" /></el-form-item>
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
import { searchStudents, saveStudent, updateStudent, deleteStudent, importStudents, getStudentStats } from '../../api'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const statsData = ref({ total_students: 0, total_classes: 0, total_grades: 0 })
const search = reactive({ keyword: '', grade: '', class_name: '', page: 1, page_size: 20 })
const classOptions = ['1班', '2班', '3班', '4班', '5班', '6班', '7班', '8班', '9班', '10班']
const form = reactive({ id: null, student_no: '', account: '', name: '', grade: '', class_name: '' })

async function loadData() {
  loading.value = true
  try {
    const params = { keyword: search.keyword, page: search.page, page_size: search.page_size }
    if (search.grade) params.grade = search.grade
    if (search.class_name) params.class_name = search.class_name
    const res = await searchStudents(params)
    list.value = res.items
    total.value = res.total
  } finally { loading.value = false }
  try { statsData.value = await getStudentStats() } catch {}
}

function showDialog(row) {
  if (row) {
    Object.assign(form, row)
  } else {
    Object.assign(form, { id: null, student_no: '', account: '', name: '', grade: '', class_name: '' })
  }
  dialogVisible.value = true
}

async function handleSave() {
  if (form.id) {
    await updateStudent(form)
  } else {
    await saveStudent(form)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  loadData()
}

async function handleDelete(id) {
  await deleteStudent(id)
  ElMessage.success('删除成功')
  loadData()
}

async function handleImport(file) {
  const res = await importStudents(file)
  ElMessage.success(res.message)
  loadData()
  return false
}

onMounted(loadData)
</script>

<style scoped>
.toolbar-left,
.toolbar-right {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
}
.stat-tags {
  display: flex;
  gap: var(--space-xs);
  margin-right: var(--space-sm);
}
.stat-tag {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  padding: 4px 10px;
  background: var(--bg-warm);
  border-radius: var(--radius-sm);
  border: 1px solid var(--divider);
}
.stat-tag em {
  font-style: normal;
  font-weight: 700;
  color: var(--primary);
  margin-right: 2px;
}
</style>
