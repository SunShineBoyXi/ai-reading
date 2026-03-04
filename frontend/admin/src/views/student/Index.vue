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

    <!-- 批量操作按钮组 -->
    <div v-if="selectedIds.length > 0" class="batch-toolbar">
      <div class="batch-info">
        已选择 <strong>{{ selectedIds.length }}</strong> 个学生
        <el-button link type="primary" @click="clearSelection">取消选择</el-button>
      </div>
      <div class="batch-actions">
        <el-button type="danger" @click="showBatchDeleteDialog">批量删除</el-button>
        <el-button type="primary" @click="showBatchAssignDialog">分配班级</el-button>
        <el-button @click="showBatchToggleDialog">禁用/启用</el-button>
        <el-button @click="showBatchResetDialog">重置密码</el-button>
      </div>
    </div>

    <div class="table-card">
      <el-table 
        ref="tableRef"
        :data="list" 
        v-loading="loading"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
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

    <!-- 新增/编辑对话框 -->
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

    <!-- 批量删除对话框 -->
    <el-dialog v-model="batchDeleteVisible" title="批量删除学生" width="480px">
      <el-alert type="warning" :closable="false" show-icon>
        <template #title>
          确定要删除选中的 <strong>{{ selectedIds.length }}</strong> 个学生吗？此操作不可恢复！
        </template>
      </el-alert>
      <template #footer>
        <el-button @click="batchDeleteVisible = false">取消</el-button>
        <el-button type="danger" @click="handleBatchDelete" :loading="batchLoading">确定删除</el-button>
      </template>
    </el-dialog>

    <!-- 批量分配班级对话框 -->
    <el-dialog v-model="batchAssignVisible" title="批量分配班级" width="480px">
      <el-form label-width="80px">
        <el-form-item label="目标年级">
          <el-select v-model="batchForm.grade" placeholder="请选择年级" style="width:100%">
            <el-option v-for="g in 9" :key="g" :label="g + '年级'" :value="String(g)" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标班级">
          <el-select v-model="batchForm.class_name" placeholder="请选择班级" style="width:100%">
            <el-option v-for="c in classOptions" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
      </el-form>
      <el-alert type="info" :closable="false" show-icon>
        将为选中的 <strong>{{ selectedIds.length }}</strong> 个学生分配到指定班级
      </el-alert>
      <template #footer>
        <el-button @click="batchAssignVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBatchAssign" :loading="batchLoading">确定</el-button>
      </template>
    </el-dialog>

    <!-- 批量禁用/启用对话框 -->
    <el-dialog v-model="batchToggleVisible" title="批量禁用/启用" width="480px">
      <el-form label-width="80px">
        <el-form-item label="操作">
          <el-radio-group v-model="batchForm.status">
            <el-radio :label="0">禁用</el-radio>
            <el-radio :label="1">启用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <el-alert type="info" :closable="false" show-icon>
        将对选中的 <strong>{{ selectedIds.length }}</strong> 个学生执行{{ batchForm.status === 0 ? '禁用' : '启用' }}操作
      </el-alert>
      <template #footer>
        <el-button @click="batchToggleVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBatchToggle" :loading="batchLoading">确定</el-button>
      </template>
    </el-dialog>

    <!-- 批量重置密码对话框 -->
    <el-dialog v-model="batchResetVisible" title="批量重置密码" width="480px">
      <el-alert type="warning" :closable="false" show-icon>
        <template #title>
          确定要重置选中的 <strong>{{ selectedIds.length }}</strong> 个学生的密码吗？<br>
          密码将重置为默认密码（学号）
        </template>
      </el-alert>
      <template #footer>
        <el-button @click="batchResetVisible = false">取消</el-button>
        <el-button type="primary" @click="handleBatchReset" :loading="batchLoading">确定重置</el-button>
      </template>
    </el-dialog>

    <!-- 批量操作结果对话框 -->
    <el-dialog v-model="batchResultVisible" title="批量操作结果" width="600px">
      <div class="batch-result">
        <div class="result-summary">
          <el-icon :size="48" :color="batchResult.success_count > 0 ? '#67C23A' : '#F56C6C'">
            <component :is="batchResult.success_count > 0 ? 'SuccessFilled' : 'CircleCloseFilled'" />
          </el-icon>
          <div class="summary-text">
            <div class="summary-title">操作完成</div>
            <div class="summary-stats">
              成功 <strong class="success">{{ batchResult.success_count }}</strong> 个，
              失败 <strong class="fail">{{ batchResult.fail_count }}</strong> 个
            </div>
          </div>
        </div>
        <div v-if="batchResult.failed_items && batchResult.failed_items.length > 0" class="failed-list">
          <div class="failed-title">失败详情：</div>
          <el-scrollbar max-height="300px">
            <div v-for="item in batchResult.failed_items" :key="item.id" class="failed-item">
              <span class="failed-name">{{ item.name }} ({{ item.student_no }})</span>
              <span class="failed-reason">{{ item.reason }}</span>
            </div>
          </el-scrollbar>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="closeBatchResult">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { 
  searchStudents, saveStudent, updateStudent, deleteStudent, importStudents, getStudentStats,
  batchDeleteStudents, batchAssignClass, batchToggleStatus, batchResetPassword
} from '../../api'
import { ElMessage } from 'element-plus'
import { SuccessFilled, CircleCloseFilled } from '@element-plus/icons-vue'

const loading = ref(false)
const list = ref([])
const total = ref(0)
const dialogVisible = ref(false)
const statsData = ref({ total_students: 0, total_classes: 0, total_grades: 0 })
const search = reactive({ keyword: '', grade: '', class_name: '', page: 1, page_size: 20 })
const classOptions = ['1班', '2班', '3班', '4班', '5班', '6班', '7班', '8班', '9班', '10班']
const form = reactive({ id: null, student_no: '', account: '', name: '', grade: '', class_name: '' })

// 批量操作相关
const tableRef = ref()
const selectedIds = ref([])
const batchLoading = ref(false)
const batchDeleteVisible = ref(false)
const batchAssignVisible = ref(false)
const batchToggleVisible = ref(false)
const batchResetVisible = ref(false)
const batchResultVisible = ref(false)
const batchForm = reactive({ grade: '', class_name: '', status: 1 })
const batchResult = reactive({ success_count: 0, fail_count: 0, failed_items: [] })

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

// 批量操作方法
function handleSelectionChange(selection) {
  selectedIds.value = selection.map(item => item.id)
}

function clearSelection() {
  tableRef.value.clearSelection()
}

function showBatchDeleteDialog() {
  batchDeleteVisible.value = true
}

function showBatchAssignDialog() {
  batchForm.grade = ''
  batchForm.class_name = ''
  batchAssignVisible.value = true
}

function showBatchToggleDialog() {
  batchForm.status = 1
  batchToggleVisible.value = true
}

function showBatchResetDialog() {
  batchResetVisible.value = true
}

async function handleBatchDelete() {
  batchLoading.value = true
  try {
    const res = await batchDeleteStudents(selectedIds.value)
    showBatchResult(res)
    batchDeleteVisible.value = false
    clearSelection()
    loadData()
  } catch (error) {
    ElMessage.error(error.message || '批量删除失败')
  } finally {
    batchLoading.value = false
  }
}

async function handleBatchAssign() {
  if (!batchForm.grade || !batchForm.class_name) {
    ElMessage.warning('请选择年级和班级')
    return
  }
  batchLoading.value = true
  try {
    const res = await batchAssignClass({
      ids: selectedIds.value,
      grade: batchForm.grade,
      class_name: batchForm.class_name
    })
    showBatchResult(res)
    batchAssignVisible.value = false
    clearSelection()
    loadData()
  } catch (error) {
    ElMessage.error(error.message || '批量分配失败')
  } finally {
    batchLoading.value = false
  }
}

async function handleBatchToggle() {
  batchLoading.value = true
  try {
    const res = await batchToggleStatus({
      ids: selectedIds.value,
      status: batchForm.status
    })
    showBatchResult(res)
    batchToggleVisible.value = false
    clearSelection()
    loadData()
  } catch (error) {
    ElMessage.error(error.message || '批量操作失败')
  } finally {
    batchLoading.value = false
  }
}

async function handleBatchReset() {
  batchLoading.value = true
  try {
    const res = await batchResetPassword(selectedIds.value)
    showBatchResult(res)
    batchResetVisible.value = false
    clearSelection()
    loadData()
  } catch (error) {
    ElMessage.error(error.message || '批量重置失败')
  } finally {
    batchLoading.value = false
  }
}

function showBatchResult(res) {
  batchResult.success_count = res.success_count || 0
  batchResult.fail_count = res.fail_count || 0
  batchResult.failed_items = res.failed_items || []
  batchResultVisible.value = true
}

function closeBatchResult() {
  batchResultVisible.value = false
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

/* 批量操作工具栏 */
.batch-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  margin-bottom: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: var(--radius-md);
  color: white;
}
.batch-info {
  font-size: 14px;
}
.batch-info strong {
  font-size: 18px;
  margin: 0 4px;
}
.batch-actions {
  display: flex;
  gap: var(--space-xs);
}

/* 批量操作结果 */
.batch-result {
  padding: 20px 0;
}
.result-summary {
  display: flex;
  align-items: center;
  gap: 16px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--divider);
}
.summary-text {
  flex: 1;
}
.summary-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 8px;
}
.summary-stats {
  font-size: 14px;
  color: var(--text-secondary);
}
.summary-stats strong {
  font-size: 16px;
  margin: 0 4px;
}
.summary-stats .success {
  color: #67C23A;
}
.summary-stats .fail {
  color: #F56C6C;
}
.failed-list {
  margin-top: 20px;
}
.failed-title {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 12px;
  color: var(--text-primary);
}
.failed-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 12px;
  margin-bottom: 8px;
  background: var(--bg-warm);
  border-radius: var(--radius-sm);
  font-size: 13px;
}
.failed-name {
  font-weight: 500;
  color: var(--text-primary);
}
.failed-reason {
  color: var(--text-secondary);
}
</style>
