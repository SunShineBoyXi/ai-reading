<template>
  <div class="class-management">
    <div class="header">
      <h2>班级管理</h2>
      <el-button type="primary" @click="showCreateDialog">创建班级</el-button>
    </div>

    <div class="filters">
      <el-form :inline="true">
        <el-form-item label="年级">
          <el-select v-model="filters.grade" placeholder="全部" clearable @change="loadClasses">
            <el-option label="一年级" value="一年级" />
            <el-option label="二年级" value="二年级" />
            <el-option label="三年级" value="三年级" />
            <el-option label="四年级" value="四年级" />
            <el-option label="五年级" value="五年级" />
            <el-option label="六年级" value="六年级" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级名称">
          <el-input v-model="filters.class_name" placeholder="搜索班级" clearable @change="loadClasses" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="loadClasses">
            <el-option label="启用" :value="1" />
            <el-option label="停用" :value="0" />
          </el-select>
        </el-form-item>
      </el-form>
    </div>

    <el-table :data="classes" v-loading="loading" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="grade" label="年级" width="100" />
      <el-table-column prop="class_num" label="班级号" width="100" />
      <el-table-column prop="class_name" label="班级名称" width="150" />
      <el-table-column prop="head_teacher_name" label="班主任" width="120" />
      <el-table-column prop="student_count" label="学生人数" width="100" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'">
            {{ row.status === 1 ? '启用' : '停用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" fixed="right" width="200">
        <template #default="{ row }">
          <el-button link type="primary" @click="viewDetail(row)">详情</el-button>
          <el-button link type="primary" @click="editClass(row)">编辑</el-button>
          <el-button link type="danger" @click="deleteClass(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.page_size"
      :total="pagination.total"
      :page-sizes="[10, 20, 50, 100]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="loadClasses"
      @size-change="loadClasses"
    />

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '创建班级' : '编辑班级'"
      width="500px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="年级" prop="grade">
          <el-select v-model="form.grade" placeholder="请选择年级" @change="updateClassName">
            <el-option label="一年级" value="一年级" />
            <el-option label="二年级" value="二年级" />
            <el-option label="三年级" value="三年级" />
            <el-option label="四年级" value="四年级" />
            <el-option label="五年级" value="五年级" />
            <el-option label="六年级" value="六年级" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级号" prop="class_num">
          <el-input v-model="form.class_num" placeholder="如：5班" @input="updateClassName" />
        </el-form-item>
        <el-form-item label="完整班级名" prop="class_name">
          <el-input v-model="form.class_name" placeholder="自动生成，可修改" />
        </el-form-item>
        <el-form-item label="班主任">
          <el-select v-model="form.head_teacher_id" placeholder="请选择班主任" clearable filterable>
            <el-option
              v-for="teacher in teachers"
              :key="teacher.id"
              :label="teacher.name"
              :value="teacher.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="班级描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :label="1">启用</el-radio>
            <el-radio :label="0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const loading = ref(false)
const classes = ref([])
const teachers = ref([])
const dialogVisible = ref(false)
const dialogMode = ref('create')
const submitting = ref(false)
const formRef = ref(null)

const filters = reactive({
  grade: '',
  class_name: '',
  status: null
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const form = reactive({
  grade: '',
  class_num: '',
  class_name: '',
  head_teacher_id: null,
  description: '',
  status: 1
})

const rules = {
  grade: [{ required: true, message: '请选择年级', trigger: 'change' }],
  class_num: [{ required: true, message: '请输入班级号', trigger: 'blur' }],
  class_name: [{ required: true, message: '请输入班级名称', trigger: 'blur' }]
}

const loadClasses = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...filters
    }
    const { data } = await axios.get('/api/classes/', { params })
    classes.value = data.items
    pagination.total = data.total
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

const loadTeachers = async () => {
  try {
    const { data } = await axios.get('/api/users/', { params: { role: 2, page_size: 1000 } })
    teachers.value = data.items
  } catch (error) {
    console.error('加载教师列表失败', error)
  }
}

const updateClassName = () => {
  if (form.grade && form.class_num) {
    form.class_name = form.grade + form.class_num
  }
}

const showCreateDialog = () => {
  dialogMode.value = 'create'
  Object.assign(form, {
    grade: '',
    class_num: '',
    class_name: '',
    head_teacher_id: null,
    description: '',
    status: 1
  })
  dialogVisible.value = true
}

const editClass = (row) => {
  dialogMode.value = 'edit'
  Object.assign(form, {
    id: row.id,
    grade: row.grade,
    class_num: row.class_num,
    class_name: row.class_name,
    head_teacher_id: row.head_teacher_id,
    description: row.description,
    status: row.status
  })
  dialogVisible.value = true
}

const submitForm = async () => {
  await formRef.value.validate()
  submitting.value = true
  try {
    if (dialogMode.value === 'create') {
      await axios.post('/api/classes/', form)
      ElMessage.success('创建成功')
    } else {
      await axios.put(`/api/classes/${form.id}`, form)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    loadClasses()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message)
  } finally {
    submitting.value = false
  }
}

const viewDetail = (row) => {
  // TODO: 跳转到详情页
  ElMessage.info('详情页开发中')
}

const deleteClass = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除班级"${row.class_name}"吗？`, '提示', {
      type: 'warning'
    })
    await axios.delete(`/api/classes/${row.id}`)
    ElMessage.success('删除成功')
    loadClasses()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || error.message)
    }
  }
}

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  loadClasses()
  loadTeachers()
})
</script>

<style scoped>
.class-management {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filters {
  margin-bottom: 20px;
}

.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
