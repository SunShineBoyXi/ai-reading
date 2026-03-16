# 批量操作接口 API 文档

## 概述

Phase 4 Week 1 新增的批量操作接口，支持学生管理和阅读任务的批量操作。

## 认证

所有接口都需要 JWT 认证，在请求头中添加：

```
Authorization: Bearer <access_token>
```

## 通用响应格式

### 成功响应

```json
{
  "success_count": 5,
  "fail_count": 2,
  "total": 7,
  "failed_items": [
    {
      "id": 123,
      "name": "张三",
      "reason": "权限不足"
    }
  ],
  "message": "成功删除 5 个学生，失败 2 个"
}
```

### 错误响应

```json
{
  "detail": "错误信息"
}
```

---

## 学生批量操作

### 1. 批量删除学生

**接口**: `POST /srms/student/batch-delete`

**权限**: 
- 超管/管理员：可删除所有学生
- 教师：只能删除自己管理班级的学生

**请求体**:
```json
{
  "ids": [1, 2, 3, 4, 5]
}
```

**响应示例**:
```json
{
  "success_count": 3,
  "fail_count": 2,
  "total": 5,
  "failed_items": [
    {
      "id": 4,
      "name": "李四",
      "reason": "权限不足，只能删除自己管理班级的学生"
    },
    {
      "id": 5,
      "reason": "学生不存在"
    }
  ],
  "message": "成功删除 3 个学生，失败 2 个"
}
```

**状态码**:
- 200: 操作完成（可能部分失败）
- 401: 未认证
- 403: 权限不足
- 500: 服务器错误

---

### 2. 批量分配班级

**接口**: `POST /srms/student/batch-assign-class`

**权限**: 
- 超管/管理员：可分配所有学生
- 教师：只能分配自己管理班级的学生

**请求体**:
```json
{
  "ids": [1, 2, 3],
  "grade": "三年级",
  "class_name": "5班"
}
```

**响应示例**:
```json
{
  "success_count": 3,
  "fail_count": 0,
  "total": 3,
  "failed_items": [],
  "message": "成功分配 3 个学生到 三年级5班，失败 0 个"
}
```

---

### 3. 批量启用/禁用（预留）

**接口**: `POST /srms/student/batch-toggle-status`

**状态**: 预留功能，需要先在 Student 表添加 `is_active` 字段

**请求体**:
```json
{
  "ids": [1, 2, 3],
  "is_active": true
}
```

**响应**:
```json
{
  "detail": "Student 表缺少 is_active 字段，请先执行数据库迁移"
}
```

**状态码**: 501 Not Implemented

---

### 4. 批量重置密码（预留）

**接口**: `POST /srms/student/batch-reset-password`

**状态**: 预留功能，需要先在 Student 表添加 `password` 字段

**请求体**:
```json
{
  "ids": [1, 2, 3],
  "new_password": "123456"
}
```

**响应**:
```json
{
  "detail": "Student 表缺少 password 字段，请先执行数据库迁移"
}
```

**状态码**: 501 Not Implemented

---

## 阅读任务批量操作

### 1. 批量删除任务

**接口**: `POST /api/reading-tasks/batch-delete`

**权限**:
- 超管/管理员：可删除所有任务
- 教师：只能删除自己创建的任务

**请求体**:
```json
{
  "task_ids": [1, 2, 3]
}
```

**响应示例**:
```json
{
  "success_count": 2,
  "fail_count": 1,
  "total": 3,
  "failed_items": [
    {
      "id": 3,
      "title": "《西游记》阅读",
      "reason": "权限不足，只能删除自己创建的任务"
    }
  ],
  "message": "成功删除 2 个任务，失败 1 个"
}
```

---

### 2. 批量分配任务

**接口**: `POST /api/reading-tasks/batch-assign`

**权限**:
- 超管/管理员：可分配所有任务
- 教师：只能分配自己创建的任务

**请求体**:
```json
{
  "task_ids": [1, 2],
  "student_ids": [10, 11, 12]
}
```

**说明**:
- 为每个学生创建每个任务的阅读记录（草稿状态）
- 如果学生已有该任务的记录，则跳过
- 总操作数 = task_ids 数量 × student_ids 数量

**响应示例**:
```json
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

---

### 3. 批量更新截止时间

**接口**: `POST /api/reading-tasks/batch-update-deadline`

**权限**:
- 超管/管理员：可更新所有任务
- 教师：只能更新自己创建的任务

**请求体**:
```json
{
  "task_ids": [1, 2, 3],
  "deadline": "2024-12-31T23:59:59"
}
```

**说明**:
- deadline 格式：ISO 8601 格式（支持带 Z 的 UTC 时间）
- 示例：`2024-12-31T23:59:59` 或 `2024-12-31T23:59:59Z`

**响应示例**:
```json
{
  "success_count": 3,
  "fail_count": 0,
  "total": 3,
  "failed_items": [],
  "message": "成功更新 3 个任务截止时间，失败 0 个"
}
```

---

## 操作日志

所有批量操作都会记录到 `operation_log` 表，包含以下信息：

- 操作用户（user_id, username）
- 操作类型（operation）
- 资源类型（resource_type: student/task）
- 资源ID列表（resource_ids）
- 操作详情（details: JSON）
- IP地址和User-Agent
- 操作状态（success/failed/partial_success）
- 错误信息（如果有）
- 操作时间（created_at）

---

## 错误码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 操作完成（可能部分失败，查看 fail_count） |
| 400 | 请求参数错误 |
| 401 | 未认证或 token 无效 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 501 | 功能未实现（预留接口） |

---

## 测试示例

### 使用 curl 测试

```bash
# 1. 登录获取 token
TOKEN=$(curl -s -X POST http://localhost:8080/srms/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | jq -r '.access_token')

# 2. 批量删除学生
curl -X POST http://localhost:8080/srms/student/batch-delete \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ids":[1,2,3]}'

# 3. 批量分配班级
curl -X POST http://localhost:8080/srms/student/batch-assign-class \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"ids":[1,2],"grade":"三年级","class_name":"5班"}'

# 4. 批量删除任务
curl -X POST http://localhost:8080/api/reading-tasks/batch-delete \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task_ids":[1,2]}'

# 5. 批量分配任务
curl -X POST http://localhost:8080/api/reading-tasks/batch-assign \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task_ids":[1],"student_ids":[10,11,12]}'

# 6. 批量更新截止时间
curl -X POST http://localhost:8080/api/reading-tasks/batch-update-deadline \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task_ids":[1,2],"deadline":"2024-12-31T23:59:59"}'
```

### 使用 Python 测试

参考项目中的 `test_batch_operations.py` 脚本。

---

## 注意事项

1. **事务处理**: 所有批量操作都使用数据库事务，部分失败不影响已成功的操作
2. **权限控制**: 教师只能操作自己管理的班级/任务，超管和管理员无限制
3. **详细结果**: 返回详细的成功/失败统计和失败原因
4. **操作日志**: 所有操作都会记录日志，便于审计和追溯
5. **预留接口**: 部分接口为预留功能，需要先进行数据库迁移

---

## Swagger 文档

启动后端服务后，访问：

- Swagger UI: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc
