# 批量操作接口快速参考 - 前端对接指南

## 🎯 给 Pixel 的对接说明

嘿 Pixel！批量操作接口已经完成，这里是你需要的所有信息。

## 📡 接口清单

### 学生批量操作

#### 1. 批量删除
```typescript
POST /srms/student/batch-delete
Content-Type: application/json
Authorization: Bearer {token}

// 请求
{
  "ids": [1, 2, 3]
}

// 响应
{
  "success_count": 2,
  "fail_count": 1,
  "total": 3,
  "failed_items": [
    {"id": 3, "name": "张三", "reason": "权限不足"}
  ],
  "message": "成功删除 2 个学生，失败 1 个"
}
```

#### 2. 批量分配班级
```typescript
POST /srms/student/batch-assign-class
Content-Type: application/json
Authorization: Bearer {token}

// 请求
{
  "ids": [1, 2, 3],
  "grade": "三年级",
  "class_name": "5班"
}

// 响应格式同上
```

#### 3. 批量启用/禁用（预留，返回 501）
```typescript
POST /srms/student/batch-toggle-status

// 请求
{
  "ids": [1, 2, 3],
  "is_active": true
}

// 响应 501
{
  "detail": "Student 表缺少 is_active 字段，请先执行数据库迁移"
}
```

#### 4. 批量重置密码（预留，返回 501）
```typescript
POST /srms/student/batch-reset-password

// 请求
{
  "ids": [1, 2, 3],
  "new_password": "123456"
}

// 响应 501
{
  "detail": "Student 表缺少 password 字段，请先执行数据库迁移"
}
```

### 阅读任务批量操作

#### 1. 批量删除任务
```typescript
POST /api/reading-tasks/batch-delete
Content-Type: application/json
Authorization: Bearer {token}

// 请求
{
  "task_ids": [1, 2, 3]
}

// 响应格式同学生批量操作
```

#### 2. 批量分配任务
```typescript
POST /api/reading-tasks/batch-assign
Content-Type: application/json
Authorization: Bearer {token}

// 请求
{
  "task_ids": [1, 2],      // 任务ID列表
  "student_ids": [10, 11, 12]  // 学生ID列表
}

// 说明：会为每个学生创建每个任务的记录
// 总操作数 = task_ids.length × student_ids.length

// 响应
{
  "success_count": 5,
  "fail_count": 1,
  "total": 6,
  "failed_items": [
    {
      "task_id": 1,
      "student_id": 10,
      "task_title": "《三国演义》阅读",
      "student_name": "张三",
      "reason": "该学生已有此任务记录"
    }
  ],
  "message": "成功分配 5 条任务记录，失败 1 条"
}
```

#### 3. 批量更新截止时间
```typescript
POST /api/reading-tasks/batch-update-deadline
Content-Type: application/json
Authorization: Bearer {token}

// 请求
{
  "task_ids": [1, 2, 3],
  "deadline": "2024-12-31T23:59:59"  // ISO 8601 格式
}

// 响应格式同学生批量操作
```

## 🎨 前端实现建议

### 1. TypeScript 类型定义

```typescript
// 批量操作请求
interface BatchDeleteRequest {
  ids: number[];
}

interface BatchAssignClassRequest {
  ids: number[];
  grade: string;
  class_name: string;
}

interface BatchAssignTaskRequest {
  task_ids: number[];
  student_ids: number[];
}

interface BatchUpdateDeadlineRequest {
  task_ids: number[];
  deadline: string; // ISO 8601
}

// 批量操作响应
interface BatchOperationResult {
  success_count: number;
  fail_count: number;
  total: number;
  failed_items: Array<{
    id?: number;
    task_id?: number;
    student_id?: number;
    name?: string;
    reason: string;
  }>;
  message: string;
}
```

### 2. API 调用示例

```typescript
// 批量删除学生
async function batchDeleteStudents(ids: number[]): Promise<BatchOperationResult> {
  const response = await fetch('/srms/student/batch-delete', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ ids })
  });
  
  if (!response.ok) {
    throw new Error('批量删除失败');
  }
  
  return response.json();
}

// 批量分配班级
async function batchAssignClass(
  ids: number[], 
  grade: string, 
  className: string
): Promise<BatchOperationResult> {
  const response = await fetch('/srms/student/batch-assign-class', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ 
      ids, 
      grade, 
      class_name: className 
    })
  });
  
  return response.json();
}

// 批量分配任务
async function batchAssignTasks(
  taskIds: number[], 
  studentIds: number[]
): Promise<BatchOperationResult> {
  const response = await fetch('/api/reading-tasks/batch-assign', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ 
      task_ids: taskIds, 
      student_ids: studentIds 
    })
  });
  
  return response.json();
}
```

### 3. 结果展示建议

```typescript
// 处理批量操作结果
function handleBatchResult(result: BatchOperationResult) {
  if (result.fail_count === 0) {
    // 全部成功
    showSuccessMessage(result.message);
  } else if (result.success_count === 0) {
    // 全部失败
    showErrorMessage('操作失败');
    showFailedItems(result.failed_items);
  } else {
    // 部分成功
    showWarningMessage(result.message);
    showFailedItems(result.failed_items);
  }
}

// 展示失败项
function showFailedItems(items: Array<any>) {
  const message = items.map(item => 
    `${item.name || item.id}: ${item.reason}`
  ).join('\n');
  
  showDialog({
    title: '部分操作失败',
    content: message,
    type: 'warning'
  });
}
```

### 4. UI 交互流程

#### 批量删除流程
```
1. 用户勾选多个学生
2. 点击"批量删除"按钮
3. 弹出确认对话框："确定删除选中的 X 个学生？"
4. 用户确认
5. 调用 API
6. 显示加载状态
7. 根据结果显示消息：
   - 全部成功：Toast 提示 "成功删除 X 个学生"
   - 部分失败：Dialog 显示失败详情
   - 全部失败：Toast 提示 "删除失败"
8. 刷新列表
```

#### 批量分配班级流程
```
1. 用户勾选多个学生
2. 点击"批量分配班级"按钮
3. 弹出对话框，选择年级和班级
4. 用户确认
5. 调用 API
6. 显示加载状态
7. 根据结果显示消息
8. 刷新列表
```

#### 批量分配任务流程
```
1. 用户勾选多个任务
2. 点击"批量分配"按钮
3. 弹出对话框，选择学生（支持多选）
4. 显示预计创建的记录数：taskIds.length × studentIds.length
5. 用户确认
6. 调用 API
7. 显示加载状态
8. 根据结果显示消息
9. 刷新列表
```

## 🎨 UI 组件建议

### 1. 批量操作按钮组
```tsx
<ButtonGroup>
  <Button 
    disabled={selectedIds.length === 0}
    onClick={handleBatchDelete}
  >
    批量删除
  </Button>
  <Button 
    disabled={selectedIds.length === 0}
    onClick={handleBatchAssignClass}
  >
    批量分配班级
  </Button>
  <Button 
    disabled={selectedIds.length === 0}
    onClick={handleBatchToggleStatus}
    tooltip="功能开发中"
  >
    批量启用/禁用
  </Button>
</ButtonGroup>
```

### 2. 结果展示对话框
```tsx
<Dialog title="批量操作结果">
  <div>
    <p>成功：{result.success_count} 个</p>
    <p>失败：{result.fail_count} 个</p>
    
    {result.failed_items.length > 0 && (
      <div>
        <h4>失败详情：</h4>
        <ul>
          {result.failed_items.map(item => (
            <li key={item.id}>
              {item.name || item.id}: {item.reason}
            </li>
          ))}
        </ul>
      </div>
    )}
  </div>
</Dialog>
```

## ⚠️ 注意事项

### 1. 权限处理
- 教师角色只能操作自己管理的班级/任务
- 如果选中的项中有无权限的，会在 `failed_items` 中返回
- 前端可以根据用户角色预先过滤可操作的项

### 2. 错误处理
- 200 状态码不代表全部成功，要检查 `fail_count`
- 401: token 过期，需要重新登录
- 403: 权限不足
- 500: 服务器错误，显示通用错误消息
- 501: 功能未实现（预留接口）

### 3. 用户体验
- 批量操作前要有确认对话框
- 显示加载状态（loading spinner）
- 操作完成后刷新列表
- 部分失败时显示详细信息
- 大批量操作（100+）考虑分批处理

### 4. 性能优化
- 批量操作后不要逐个刷新，统一刷新列表
- 考虑使用乐观更新（先更新 UI，失败再回滚）
- 大批量操作显示进度条

## 🔗 相关文档

- 详细 API 文档：`docs/BATCH-OPERATIONS-API.md`
- 开发报告：`docs/PHASE4-WEEK1-DAY1-3-REPORT.md`
- Swagger 文档：http://localhost:8080/docs

## 💬 联调说明

1. 后端服务地址：`http://localhost:8080`
2. 测试账号：
   - 超管：admin / admin123
   - 教师：teacher / teacher123
3. 测试脚本：`backend/test_batch_operations.py`
4. 有问题随时找我！

---

**Forge 🔧**  
批量操作接口已就绪，等你来对接！
