<template>
  <div class="question-management">
    <div class="header">
      <h2>题目管理</h2>
      <el-button type="primary" @click="showCreateDialog">创建题目</el-button>
    </div>

    <div class="filters">
      <el-form :inline="true">
        <el-form-item label="题目标题">
          <el-input v-model="filters.title" placeholder="搜索题目" clearable @change="loadQuestions" />
        </el-form-item>
        <el-form-item label="题目类型">
          <el-select v-model="filters.type" placeholder="全部" clearable @change="loadQuestions">
            <el-option label="单选题" :value="0" />
            <el-option label="多选题" :value="1" />
            <el-option label="判断题" :value="2" />
            <el-option label="填空题" :value="3" />
            <el-option label="简答题" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="filters.difficulty" placeholder="全部" clearable @change="loadQuestions">
            <el-option label="简单" :value="1" />
            <el-option label="中等" :value="2" />
            <el-option label="困难" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" placeholder="全部" clearable @change="loadQuestions">
            <el-option label="草稿" :value="0" />
            <el-option label="待审核" :value="1" />
            <el-option label="已发布" :value="2" />
            <el-option label="已下架" :value="3" />
          </el-select>
        </el-form-item>
      </el-form>
    </div>

    <el-table :data="questions" v-loading="loading" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="题目标题" min-width="200" show-overflow-tooltip />
      <el-table-column label="类型" width="100">
        <template #default="{ row }">
          <el-tag>{{ getTypeLabel(row.type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="难度" width="100">
        <template #default="{ row }">
          <el-tag :type="getDifficultyType(row.difficulty)">
            {{ getDifficultyLabel(row.difficulty) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="category" label="分类" width="120" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">
            {{ getStatusLabel(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="use_count" label="使用次数" width="100" />
      <el-table-column label="正确率" width="100">
        <template #default="{ row }">
          {{ (row.correct_rate * 100).toFixed(1) }}%
        </template>
      </el-table-column>
      <el-table-column prop="creator_name" label="创建人" width="120" />
      <el-table-column label="操作" fixed="right" width="200">
        <template #default="{ row }">
          <el-button link type="primary" @click="viewDetail(row)">详情</el-button>
          <el-button link type="primary" @click="editQuestion(row)">编辑</el-button>
          <el-button link type="danger" @click="deleteQuestion(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="pagination.page"
      v-model:page-size="pagination.page_size"
      :total="pagination.total"
      :page-sizes="[10, 20, 50, 100]"
      layout="total, sizes, prev, pager, next, jumper"
      @current-change="loadQuestions"
      @size-change="loadQuestions"
    />

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'create' ? '创建题目' : '编辑题目'"
      width="800px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="题目标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入题目标题" />
        </el-form-item>
        <el-form-item label="题目内容" prop="content">
          <el-input v-model="form.content" type="textarea" :rows="4" placeholder="支持Markdown格式" />
        </el-form-item>
        <el-form-item label="题目类型" prop="type">
          <el-select v-model="form.type" placeholder="请选择题目类型">
            <el-option label="单选题" :value="0" />
            <el-option label="多选题" :value="1" />
            <el-option label="判断题" :value="2" />
            <el-option label="填空题" :value="3" />
            <el-option label="简答题" :value="4" />
          </el-select>
        </el-form-item>
        <el-form-item label="选项" v-if="[0, 1, 2].includes(form.type)">
          <div v-if="form.type === 2">
            <el-radio-group v-model="form.options.correct">
              <el-radio label="true">正确</el-radio>
              <el-radio label="false">错误</el-radio>
            </el-radio-group>
          </div>
          <div v-else>
            <el-input
              v-for="(option, index) in form.options.items"
              :key="index"
              v-model="form.options.items[index]"
              :placeholder="`选项 ${String.fromCharCode(65 + index)}`"
              style="margin-bottom: 10px"
            >
              <template #append>
                <el-button @click="removeOption(index)" v-if="form.options.items.length > 2">删除</el-button>
              </template>
            </el-input>
            <el-button @click="addOption" v-if="form.options.items.length < 10">添加选项</el-button>
          </div>
        </el-form-item>
        <el-form-item label="参考答案" prop="answer">
          <el-input v-model="form.answer" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="答案解析">
          <el-input v-model="form.analysis" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="难度" prop="difficulty">
          <el-radio-group v-model="form.difficulty">
            <el-radio :label="1">简单</el-radio>
            <el-radio :label="2">中等</el-radio>
            <el-radio :label="3">困难</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" placeholder="如：阅读理解" />
        </el-form-item>
        <el-form-item label="关联书籍">
          <el-input v-model="form.book_name" placeholder="选填" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :label="0">草稿</el-radio>
            <el-radio :label="1">待审核</el-radio>
            <el-radio :label="2">已发布</el-radio>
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
import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const loading = ref(false)
const questions = ref([])
const dialogVisible = ref(false)
const dialogMode = ref('create')
const submitting = ref(false)
const formRef = ref(null)

const filters = reactive({
  title: '',
  type: null,
  difficulty: null,
  status: null
})

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const form = reactive({
  title: '',
  content: '',
  type: 0,
  options: { items: ['', '', '', ''], correct: 'true' },
  answer: '',
  analysis: '',
  difficulty: 2,
  category: '',
  book_name: '',
  status: 0
})

const rules = {
  title: [{ required: true, message: '请输入题目标题', trigger: 'blur' }],
  content: [{ required: true, message: '请输入题目内容', trigger: 'blur' }],
  type: [{ required: true, message: '请选择题目类型', trigger: 'change' }],
  answer: [{ required: true, message: '请输入参考答案', trigger: 'blur' }]
}

const getTypeLabel = (type) => {
  const labels = ['单选', '多选', '判断', '填空', '简答']
  return labels[type] || ''
}

const getDifficultyLabel = (difficulty) => {
  const labels = ['', '简单', '中等', '困难']
  return labels[difficulty] || ''
}

const getDifficultyType = (difficulty) => {
  const types = ['', 'success', '', 'danger']
  return types[difficulty] || ''
}

const getStatusLabel = (status) => {
  const labels = ['草稿', '待审核', '已发布', '已下架']
  return labels[status] || ''
}

const getStatusType = (status) => {
  const types = ['info', 'warning', 'success', 'danger']
  return types[status] || ''
}

const loadQuestions = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.page_size,
      ...filters
    }
    const { data } = await axios.get('/api/questions/', { params })
    questions.value = data.items
    pagination.total = data.total
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  } finally {
    loading.value = false
  }
}

const showCreateDialog = () => {
  dialogMode.value = 'create'
  Object.assign(form, {
    title: '',
    content: '',
    type: 0,
    options: { items: ['', '', '', ''], correct: 'true' },
    answer: '',
    analysis: '',
    difficulty: 2,
    category: '',
    book_name: '',
    status: 0
  })
  dialogVisible.value = true
}

const editQuestion = async (row) => {
  dialogMode.value = 'edit'
  try {
    const { data } = await axios.get(`/api/questions/${row.id}`)
    Object.assign(form, {
      id: data.id,
      title: data.title,
      content: data.content,
      type: data.type,
      options: data.options || { items: ['', '', '', ''], correct: 'true' },
      answer: data.answer,
      analysis: data.analysis,
      difficulty: data.difficulty,
      category: data.category,
      book_name: data.book_name,
      status: data.status
    })
    dialogVisible.value = true
  } catch (error) {
    ElMessage.error('加载失败：' + (error.response?.data?.detail || error.message))
  }
}

const addOption = () => {
  form.options.items.push('')
}

const removeOption = (index) => {
  form.options.items.splice(index, 1)
}

const submitForm = async () => {
  await formRef.value.validate()
  submitting.value = true
  try {
    const payload = { ...form }
    if (![0, 1, 2].includes(form.type)) {
      payload.options = null
    }
    if (dialogMode.value === 'create') {
      await axios.post('/api/questions/', payload)
      ElMessage.success('创建成功')
    } else {
      await axios.put(`/api/questions/${form.id}`, payload)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    loadQuestions()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || error.message)
  } finally {
    submitting.value = false
  }
}

const viewDetail = (row) => {
  ElMessage.info('详情页开发中')
}

const deleteQuestion = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除题目"${row.title}"吗？`, '提示', {
      type: 'warning'
    })
    await axios.delete(`/api/questions/${row.id}`)
    ElMessage.success('删除成功')
    loadQuestions()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || error.message)
    }
  }
}

watch(() => form.type, (newType) => {
  if (newType === 2) {
    form.options = { correct: 'true' }
  } else if ([0, 1].includes(newType)) {
    form.options = { items: ['', '', '', ''] }
  }
})

onMounted(() => {
  loadQuestions()
})
</script>

<style scoped>
.question-management {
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
