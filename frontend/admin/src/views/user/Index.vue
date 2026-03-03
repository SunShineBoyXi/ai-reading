<template>
  <div>
    <div class="page-toolbar">
      <div class="toolbar-left">
        <el-input v-model="search.keyword" placeholder="搜索用户名/姓名" clearable style="width:200px" @keyup.enter="loadData" />
        <el-select v-model="search.role" placeholder="角色筛选" clearable style="width:120px">
          <el-option label="教师" :value="2" />
          <el-option label="家长" :value="3" />
        </el-select>
        <el-button type="primary" @click="loadData">搜索</el-button>
      </div>
      <div class="toolbar-right">
        <el-button type="primary" @click="showDialog()">新增用户</el-button>
        <el-upload :show-file-list="false" :before-upload="handleImport" accept=".xlsx,.xls" style="display:inline-block">
          <el-button>批量导入</el-button>
        </el-upload>
      </div>
    </div>

    <div class="table-card">
      <el-table :data="list" v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="账号" />
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="class_name" label="班级" />
        <el-table-column label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="roleType(row.role)" size="small">{{ roleMap[row.role] }}</el-tag>
          </template>
        </el-table-column>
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑用户' : '新增用户'" width="480px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="账号"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="form.password" type="password" :placeholder="form.id ? '留空不修改' : '请输入密码'" /></el-form-item>
        <el-form-item label="班级"><el-input v-model="form.class_name" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role">
            <el-option label="教师" :value="2" />
            <el-option label="家长" :value="3" />
          </el-select>
        </el-form-item>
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
import { searchUsers, saveUser, deleteUser, bulkImportUsers, register } from '../../api'
import { ElMessage } from 'element-plus'

const roleMap = { 0: '超管', 1: '管理员', 2: '教师', 3: '家长' }
const roleType = (r) => ({ 0: 'danger', 1: 'warning', 2: '', 3: 'info' }[r] || 'info')

const loading = ref(false)
const list = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const search = reactive({ keyword: '', role: null, page: 1, page_size: 20 })
const form = reactive({ id: null, username: '', name: '', password: '', class_name: '', role: 2 })

async function loadData() {
  loading.value = true
  try {
    const res = await searchUsers(search)
    list.value = res.items
    total.value = res.total
  } finally { loading.value = false }
}

function showDialog(row) {
  if (row) {
    Object.assign(form, { ...row, password: '' })
  } else {
    Object.assign(form, { id: null, username: '', name: '', password: '', class_name: '', role: 2 })
  }
  dialogVisible.value = true
}

async function handleSave() {
  if (form.id) {
    await saveUser(form)
  } else {
    await register(form)
  }
  ElMessage.success('保存成功')
  dialogVisible.value = false
  loadData()
}

async function handleDelete(id) {
  await deleteUser(id)
  ElMessage.success('删除成功')
  loadData()
}

async function handleImport(file) {
  const res = await bulkImportUsers(file)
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
</style>
