# 📡 API 接口文档

> 基础地址：`http://localhost:8000`
> 交互式文档：`http://localhost:8000/docs`（Swagger UI）

## 认证说明

除登录和学生登录接口外，所有接口均需要在请求头中携带 JWT Token：

```
Authorization: Bearer <access_token>
```

Token 有效期为 480 分钟（8 小时），通过登录接口获取。

### 角色权限

| role 值 | 角色 | 说明 |
|---------|------|------|
| 0 | 超级管理员 | 全部权限 |
| 1 | 管理员 | 管理教师和家长，不能操作超管 |
| 2 | 教师 | 管理自己班级的学生和数据 |
| 3 | 家长 | 查看权限 |

---

## 1. 通用接口

### 健康检查

```
GET /health
```

**认证**：无需

**返回**：
```json
{ "status": "ok" }
```

### 根路径

```
GET /
```

**认证**：无需

**返回**：
```json
{ "message": "AI Reading Platform API", "version": "1.0.0" }
```

---

## 2. 用户管理 `/user`

### 2.1 用户登录

```
POST /user/login
```

**认证**：无需

**请求体**：
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**返回**：
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": 1,
  "name": "超级管理员",
  "role": 0
}
```

**错误**：
- `400` 账号或密码错误
- `400` 账号已禁用

### 2.2 创建用户

```
POST /user/register
```

**认证**：需要（超管 / 管理员）

**请求体**：
```json
{
  "username": "teacher01",
  "password": "123456",
  "name": "张老师",
  "class_name": "三年级5班",
  "role": 2
}
```

**返回**：UserOut 对象

**错误**：
- `400` 用户名已存在
- `403` 管理员不能创建超管/管理员

### 2.3 搜索用户

```
POST /user/search
```

**认证**：需要

**请求体**：
```json
{
  "keyword": "张",
  "role": 2,
  "page": 1,
  "page_size": 20
}
```

**返回**：
```json
{
  "items": [{ "id": 1, "username": "...", "name": "...", "class_name": "...", "role": 2, "is_active": true, "created_at": "..." }],
  "total": 10,
  "page": 1,
  "page_size": 20
}
```

> 管理员只能看到教师和家长（role 2、3）。

### 2.4 更新用户

```
POST /user/save
```

**认证**：需要（超管 / 管理员）

**请求体**：
```json
{
  "id": 2,
  "name": "张老师（新）",
  "password": "newpass"
}
```

**返回**：UserOut 对象

### 2.5 删除用户

```
DELETE /user/action?user_id=2
```

**认证**：需要（超管 / 管理员）

**返回**：
```json
{ "message": "删除成功" }
```

### 2.6 获取教师班级列表

```
GET /user/teacher_class?teacher_id=2
```

**认证**：需要

**返回**：TeacherClassOut 数组

### 2.7 添加教师班级

```
POST /user/teacher_class
```

**认证**：需要（超管 / 管理员）

**请求体**：
```json
{
  "teacher_id": 2,
  "grade": "三年级",
  "class_num": "5",
  "class_name": "三年级5班",
  "is_primary": true
}
```

### 2.8 删除教师班级

```
DELETE /user/teacher_class?class_id=1
```

**认证**：需要（超管 / 管理员）

---

## 3. 学生管理 `/srms/student`

### 3.1 搜索学生

```
POST /srms/student/search
```

**认证**：需要（教师仅看自己班级）

**请求体**：
```json
{
  "keyword": "小明",
  "grades": ["三年级"],
  "classes": ["三年级5班"],
  "page": 1,
  "page_size": 20
}
```

**返回**：PageResponse，items 中每项包含 `reading_count` 和 `total_score`。

### 3.2 创建学生

```
POST /srms/student/save
```

**认证**：需要

**请求体**：
```json
{
  "student_no": "2024001",
  "account": "xiaoming",
  "name": "小明",
  "grade": "三年级",
  "class_name": "三年级5班"
}
```

**错误**：`400` 学号已存在

### 3.3 更新学生

```
PUT /srms/student/save
```

**认证**：需要

**请求体**：
```json
{
  "id": 1,
  "name": "小明（改）",
  "grade": "四年级"
}
```

### 3.4 删除学生

```
DELETE /srms/student/delete?student_id=1
```

**认证**：需要

### 3.5 统计概览

```
GET /srms/student/stats
```

**认证**：需要

**返回**：
```json
{
  "total_students": 120,
  "total_classes": 6,
  "total_grades": 3,
  "total_records": 0,
  "read_count": 0,
  "unread_count": 0
}
```

### 3.6 学生登录（学生端）

```
POST /srms/student/login
```

**认证**：无需

**请求体**：
```json
{
  "name": "小明",
  "student_no": "2024001"
}
```

**返回**：
```json
{
  "id": 1,
  "name": "小明",
  "student_no": "2024001",
  "grade": "三年级",
  "class_name": "三年级5班"
}
```

**错误**：`400` 学号或姓名不匹配

---

## 4. 阅读记录 `/srms`

### 4.1 搜索阅读记录

```
POST /srms/readingreport/search
```

**认证**：需要（教师仅看自己班级）

**请求体**：
```json
{
  "student_id": 1,
  "book_name": "西游记",
  "page": 1,
  "page_size": 20
}
```

**返回**：PageResponse，items 中每项包含 `student_name` 和 `student_no`。

### 4.2 创建阅读记录

```
POST /srms/readingreport/save
```

**认证**：需要

**请求体**：
```json
{
  "student_id": 1,
  "book_name": "西游记",
  "report": "这本书讲述了...",
  "score": 85.5,
  "chat_id": ""
}
```

**错误**：
- `400` 学生不存在
- `400` 书籍名称不能为空
- `400` 评分必须在 0-100 之间

### 4.3 更新阅读记录

```
PUT /srms/readingreport/save
```

**认证**：需要

**请求体**：
```json
{
  "id": 1,
  "score": 90,
  "is_read": true,
  "reader": "张老师"
}
```

### 4.4 删除阅读记录

```
DELETE /srms/readingreport/delete?record_id=1
```

**认证**：需要

### 4.5 搜索班级报告

```
POST /srms/class-reports/search?grade=三年级&class_name=三年级5班&is_read=false&page=1&page_size=20
```

**认证**：需要（教师仅看自己班级）

**返回**：PageResponse

### 4.6 标记已读

```
POST /srms/class-reports/mark-read?record_id=1
```

**认证**：需要

**返回**：
```json
{ "message": "已标记已读" }
```

### 4.7 批量标记已读

```
POST /srms/class-reports/batch-mark-read
```

**认证**：需要

**请求体**：
```json
[1, 2, 3]
```

**返回**：
```json
{ "message": "已标记3条为已读" }
```

### 4.8 添加学生聊天记录

```
POST /srms/student-chat/add
```

**认证**：无需

**请求体**：
```json
{
  "student_id": 1,
  "chat_id": "uuid-xxx",
  "app_id": "reading-agent",
  "title": "关于西游记的讨论"
}
```

### 4.9 查询学生聊天列表

```
GET /srms/student-chat/by-student?student_id=1&app_id=reading-agent
```

**认证**：无需

**返回**：ChatOut 数组

### 4.10 查询单条聊天

```
GET /srms/student-chat/by-chat?chat_id=uuid-xxx
```

**认证**：无需

---

## 5. 班级讨论 `/srms/discussions`

### 5.1 讨论列表

```
GET /srms/discussions/?keyword=&grade=&class_name=&page=1&page_size=20
```

**认证**：需要

**返回**：PageResponse，items 中每项包含 `message_count` 和 `creator_name`。置顶讨论排在前面。

### 5.2 创建讨论

```
POST /srms/discussions/
```

**认证**：需要

**请求体**：
```json
{
  "title": "《西游记》读后感分享",
  "description": "请同学们分享读后感",
  "grade": "三年级",
  "class_name": "三年级5班",
  "mode": 0,
  "is_public": true,
  "access_code": "",
  "story_tags": []
}
```

**mode 说明**：`0` 普通讨论 / `1` 辩论模式 / `2` 故事模式

### 5.3 获取讨论详情

```
GET /srms/discussions/{discussion_id}
```

**认证**：需要

### 5.4 更新讨论

```
PUT /srms/discussions/{discussion_id}
```

**认证**：需要

**请求体**：同创建

### 5.5 删除讨论

```
DELETE /srms/discussions/{discussion_id}
```

**认证**：需要

### 5.6 置顶 / 取消置顶

```
POST /srms/discussions/{discussion_id}/pin
```

**认证**：需要

**返回**：
```json
{ "is_pinned": true }
```

### 5.7 验证访问码

```
POST /srms/discussions/{discussion_id}/verify
```

**认证**：无需

**请求体**：
```json
{ "access_code": "1234" }
```

**错误**：`400` 访问码错误

### 5.8 获取讨论消息

```
GET /srms/discussions/{discussion_id}/messages?page=1&page_size=50
```

**认证**：无需

**返回**：MessageOut 数组（按发送时间升序）

### 5.9 发送讨论消息

```
POST /srms/discussions/{discussion_id}/messages?sender_id=1
```

**认证**：无需

**请求体**：
```json
{
  "content": "我觉得孙悟空很勇敢",
  "msg_type": "text",
  "stance": ""
}
```

**msg_type**：`text` / `image` / `file`

**错误**：
- `404` 讨论不存在
- `400` 发送者不存在
- `400` 消息内容不能为空

### 5.10 AI 总结讨论

```
POST /srms/discussions/{discussion_id}/summarize
```

**认证**：需要

**返回**：
```json
{ "message": "AI总结功能待接入", "discussion_id": 1 }
```

> 此接口为预留接口，AI 总结功能待后续接入。

---

## 6. AI 对话 `/api`

### 6.1 AI 聊天（SSE 流式）

```
POST /api/chat
```

**认证**：无需

**请求体**：
```json
{
  "message": "请介绍一下《西游记》",
  "chat_id": "",
  "app_id": "",
  "student_id": 1
}
```

**返回**：`text/event-stream`（SSE 流式响应）

响应头包含 `X-Chat-Id`，若请求未传 `chat_id` 则自动生成。

流式数据格式与 OpenAI 兼容：
```
data: {"choices":[{"delta":{"content":"《西游记》是..."}}]}

data: [DONE]
```

### 6.2 TTS 语音合成（预留）

```
POST /api/tts?text=你好&voice=zh-CN-XiaoxiaoNeural
```

**认证**：无需

**返回**：
```json
{ "message": "TTS 接口待接入", "text": "你好", "voice": "zh-CN-XiaoxiaoNeural" }
```

---

## 7. 文件管理 `/api/files`

### 7.1 上传文件

```
POST /api/files/upload
```

**认证**：需要

**请求**：`multipart/form-data`，字段名 `file`

**支持格式**：`.pdf` `.docx` `.doc` `.txt` `.xlsx` `.xls`

**大小限制**：10MB

**返回**：
```json
{
  "filename": "原始文件名.pdf",
  "saved_name": "uuid.pdf",
  "size": 102400,
  "url": "/api/files/download/uuid.pdf"
}
```

### 7.2 文件列表

```
GET /api/files/list
```

**认证**：需要

**返回**：
```json
[
  { "name": "uuid.pdf", "size": 102400, "url": "/api/files/download/uuid.pdf" }
]
```

### 7.3 下载文件

```
GET /api/files/download/{filename}
```

**认证**：需要

**返回**：文件流

---

## 8. 排行榜 & 统计 `/api`

### 8.1 学生阅读排行

```
GET /api/student-ranking?limit=20
```

**认证**：需要

**返回**：
```json
[
  {
    "rank": 1,
    "id": 1,
    "name": "小明",
    "student_no": "2024001",
    "grade": "三年级",
    "class_name": "三年级5班",
    "record_count": 15,
    "total_score": 1280.5
  }
]
```

### 8.2 使用量排行

```
GET /api/usage-ranking?limit=20
```

**认证**：需要

**返回**：
```json
[
  {
    "rank": 1,
    "id": 1,
    "name": "小明",
    "student_no": "2024001",
    "grade": "三年级",
    "class_name": "三年级5班",
    "chat_count": 42
  }
]
```

### 8.3 各年级阅读统计

```
GET /api/stats/reading-by-grade
```

**认证**：需要

**返回**：
```json
[
  { "grade": "三年级", "count": 120 },
  { "grade": "四年级", "count": 85 }
]
```

### 8.4 书籍评分统计

```
GET /api/stats/book-scores?limit=20
```

**认证**：需要

**返回**：
```json
[
  { "book_name": "西游记", "avg_score": 88.5, "count": 30 },
  { "book_name": "三国演义", "avg_score": 85.2, "count": 25 }
]
```

---

## 9. 批量导入

### 9.1 批量导入用户

```
POST /user/bulk_import
```

**认证**：需要（超管 / 管理员）

**请求**：`multipart/form-data`，字段名 `file`（Excel 文件）

**Excel 列名**：`账号`、`姓名`、`密码`、`班级名称`、`权限`

> 密码为空时默认 `123456`，权限为空时默认 `2`（教师）。用户名重复则跳过。

**返回**：
```json
{ "message": "导入完成：成功 10 条，跳过 2 条" }
```

### 9.2 批量导入学生

```
POST /srms/student/import
```

**认证**：需要

**请求**：`multipart/form-data`，字段名 `file`（Excel 文件）

**Excel 列名**：`学号`、`账号`、`姓名`、`班级`、`年级`

> 学号重复则跳过。

**返回**：
```json
{ "message": "导入完成：成功 50 条，跳过 3 条" }
```
