# 回归测试报告

- 测试日期: 2026-02-25
- 测试人员: Scout 🔍
- 测试范围: 全量代码审查（后端 API + 数据库模型 + 前端管理端/学生端）
- 测试方法: 静态代码审查 + 逻辑分析

---

## 一、之前 Bug 修复验证

| # | Bug 描述 | 严重程度 | 验证结果 |
|---|---------|---------|---------|
| 1 | 注册接口认证问题 | P0 | ✅ 已修复 — `/user/register` 已正确添加 `require_role(0, 1)` 依赖 |
| 2 | 字段校验问题 | P1 | ✅ 已修复 — Schema 中 `StudentCreate.name` 有 `max_length=50`，`ReadingRecordCreate.book_name` 有 `min_length=1`，`score` 有 `ge=0, le=100` |
| 3 | token 存储问题 | P0 | ✅ 已修复 — admin `store/user.js` 的 `setUser()` 正确存储 `access_token` 到 localStorage，key 为 `token` |
| 4 | 下拉选择问题 | P2 | ✅ 已修复 — 用户管理角色下拉使用 `:value` 绑定数字类型 |
| 5 | 消息分页问题 | P1 | ✅ 已修复 — `list_messages` 接口支持 `page` + `page_size` 参数，学生端 Detail.vue 实现了滚动加载更多 |
| 6 | 日志相关问题 | P3 | ✅ 已修复 — `main.py` 配置了 `logging.basicConfig` |

---

## 二、后端代码审查

### 2.1 路由定义 — ✅ 通过

所有 8 个路由模块已正确注册到 `main.py`：
- `user.router` → `/user`
- `student.router` → `/srms/student`
- `reading.router` → `/srms`
- `discussion.router` → `/srms/discussions`
- `ai_chat.router` → `/api`
- `files.router` → `/api/files`
- `ranking.router` → `/api`
- `bulk_import.router` → 无前缀（`/user/bulk_import`, `/srms/student/import`）

### 2.2 数据库模型 — ✅ 通过

7 个模型定义完整，关联关系正确：
- `SysUser` ↔ `TeacherClass`（一对多，cascade delete-orphan）
- `SysUser` ↔ `ClassDiscussion`（一对多，SET NULL）
- `Student` ↔ `ReadingRecord`（一对多，cascade delete-orphan）
- `Student` ↔ `StudentChat`（一对多，cascade delete-orphan）
- `ClassDiscussion` ↔ `DiscussionMessage`（一对多，cascade delete-orphan）
- `DiscussionMessage` → `Student`（多对一，SET NULL）

### 2.3 认证中间件 — ✅ 通过

- JWT 认证使用 `HTTPBearer` + `jose` 库
- `get_current_user` 正确验证 token、解析 user_id、检查 is_active
- `require_role` 装饰器正确实现角色权限控制
- 注册接口已加认证保护
- 管理员权限边界正确（role=1 不能操作 role=0,1）

### 2.4 错误处理 — ⚠️ 有改进空间

- 各接口均有基本的 404/400/403 错误处理
- 缺少全局异常处理器（数据库连接失败、未预期异常等会返回 500 裸错误）

### 2.5 输入校验 — ⚠️ 有改进空间

- Pydantic Schema 提供了基本校验
- 分页参数有 `ge=1` 和 `le=100` 限制
- `ReadingRecordCreate` 的 `score` 在 Schema 和 API 层都做了双重校验

---

## 三、前端代码审查

### 3.1 管理端（admin）

#### API 调用 — ⚠️ 发现问题

| 状态 | 说明 |
|------|------|
| ✅ | 所有 API 路径与后端路由匹配 |
| ✅ | axios 拦截器正确处理 401 跳转登录 |
| ✅ | token 正确附加到 Authorization header |
| 🐛 | **用户管理页面 `handleSave` 调用了未导入的 `register` 函数**（见 Bug #NEW-01） |
| ✅ | 学生搜索远程方法传参字段名不匹配（见 Bug #NEW-02） |

#### 路由配置 — ✅ 通过

- 路由守卫正确检查 token 和角色权限
- 已登录用户访问 `/login` 自动跳转首页
- `roles` meta 正确限制用户管理页面仅 role 0,1 可访问

#### 状态管理 — ✅ 通过

- Pinia store 正确同步 localStorage
- `setUser` / `logout` 完整清理状态
- `isAdmin` / `isSuperAdmin` 计算正确

### 3.2 学生端（student）

#### API 调用 — ✅ 通过

| 状态 | 说明 |
|------|------|
| ✅ | SSE 流式对话实现正确，使用 fetch + ReadableStream |
| ✅ | 讨论消息发送正确拼接 `sender_id` query 参数 |
| ✅ | 排行榜 API 需要认证但学生端未传 token（见 Bug #NEW-03） |

#### 路由配置 — ✅ 通过

- 需要登录的页面（chat、history）正确设置 `requiresAuth`
- 路由守卫检查 `student_id` 存在性

#### 状态管理 — ✅ 通过

- 学生信息完整存储到 localStorage（id, name, student_no, grade, class_name）
- `isLoggedIn` 和 `isTeacherGroup` 计算属性正确

---

## 四、发现的新问题

### Bug #NEW-01: 管理端用户管理页面新增用户调用未导入函数

- 严重程度: **P0（阻塞）**
- 影响范围: 管理端 → 用户管理 → 新增用户
- 文件: `frontend/admin/src/views/user/Index.vue`
- 复现步骤:
  1. 登录管理端
  2. 进入用户管理页面
  3. 点击"新增用户"
  4. 填写表单，点击"确定"
- 预期行为: 成功创建用户
- 实际行为: JS 报错 `register is not defined`，新增失败
- 原因: `handleSave` 函数中新增用户时调用 `register(form)`，但 script setup 中只从 `../../api` 导入了 `searchUsers, saveUser, deleteUser, bulkImportUsers`，未导入 `register`
- 修复建议: 在 import 中添加 `register`：
  ```js
  import { searchUsers, saveUser, deleteUser, bulkImportUsers, register } from '../../api'
  ```

---

### Bug #NEW-02: 阅读记录页面学生搜索传参字段名不匹配

- 严重程度: **P1（严重）**
- 影响范围: 管理端 → 阅读记录 → 新增记录 → 搜索学生下拉
- 文件: `frontend/admin/src/views/reading/Index.vue`
- 复现步骤:
  1. 进入阅读记录页面
  2. 点击"新增记录"
  3. 在学生下拉框中输入姓名搜索
- 预期行为: 返回匹配的学生列表
- 实际行为: 搜索无结果或返回全部数据
- 原因: `searchStudentList` 函数传参 `{ name: query, ... }`，但后端 `StudentSearch` Schema 的搜索字段是 `keyword`（不是 `name`）
- 修复建议:
  ```js
  const res = await searchStudents({ keyword: query, page: 1, page_size: 20 })
  ```

---

### Bug #NEW-03: 学生端排行榜和首页 API 需要管理端认证

- 严重程度: **P1（严重）**
- 影响范围: 学生端 → 首页排行榜
- 文件: `frontend/student/src/views/Home.vue` + `backend/app/api/ranking.py`
- 复现步骤:
  1. 学生登录后进入首页
  2. 查看排行榜数据
- 预期行为: 正常显示排行榜
- 实际行为: 排行榜 API（`/api/student-ranking`、`/api/usage-ranking`）要求 `get_current_user` 认证（JWT Bearer token），但学生端登录不产生 JWT token，且 `request.js` 未附加任何认证头，导致 401 错误
- 原因: 排行榜接口使用了管理端的 `get_current_user` 依赖，但学生端没有 JWT 认证机制（学生登录只返回学生信息，不返回 token）
- 修复建议: 排行榜接口移除认证要求，或为学生端也生成 JWT token

---

### Bug #NEW-04: 学生端讨论列表/详情 API 需要管理端认证

- 严重程度: **P1（严重）**
- 影响范围: 学生端 → 班级讨论列表、讨论详情
- 文件: `backend/app/api/discussion.py`
- 复现步骤:
  1. 学生登录后进入班级讨论页面
- 预期行为: 正常显示讨论列表
- 实际行为: `GET /srms/discussions/` 和 `GET /srms/discussions/{id}` 要求 `get_current_user`（JWT），学生端无 JWT token，返回 401
- 修复建议: 讨论列表和详情接口改为可选认证，或为学生端生成 token

---

### Bug #NEW-05: 学生端创建讨论 API 需要管理端认证

- 严重程度: **P2（一般）**
- 影响范围: 学生端 → 创建讨论
- 文件: `backend/app/api/discussion.py` + `frontend/student/src/views/discussion/Index.vue`
- 原因: `POST /srms/discussions/` 需要 `get_current_user`（SysUser），但学生端调用时无 JWT token。且 `creator_id` 绑定的是 `SysUser.id`，学生创建讨论在数据模型上也不合理
- 修复建议: 学生端创建讨论功能需要重新设计，或限制仅教师可创建

---

### Bug #NEW-06: 学生端聊天记录 API 无认证保护

- 严重程度: **P2（一般）**
- 影响范围: 安全性
- 文件: `backend/app/api/reading.py`
- 描述: `POST /srms/student-chat/add`、`GET /srms/student-chat/by-student`、`GET /srms/student-chat/by-chat` 三个接口完全无认证，任何人可以查看/创建任意学生的聊天记录
- 修复建议: 添加认证或至少验证 student_id 的合法性

---

### Bug #NEW-07: 文件下载接口存在路径遍历风险

- 严重程度: **P2（一般）**
- 影响范围: 安全性
- 文件: `backend/app/api/files.py`
- 描述: `GET /api/files/download/{filename}` 直接拼接 `filename` 到路径，未校验 `..` 等路径遍历字符。攻击者可通过 `../../../etc/passwd` 读取任意文件
- 修复建议:
  ```python
  import os
  safe_path = os.path.realpath(os.path.join(settings.UPLOAD_DIR, filename))
  if not safe_path.startswith(os.path.realpath(settings.UPLOAD_DIR)):
      raise HTTPException(status_code=400, detail="非法文件名")
  ```

---

### Bug #NEW-08: 学生登录接口无防暴力破解机制

- 严重程度: **P3（轻微）**
- 影响范围: 安全性
- 文件: `backend/app/api/student.py`
- 描述: `POST /srms/student/login` 无速率限制，攻击者可暴力枚举学号+姓名组合
- 修复建议: 添加 IP 级别的速率限制

---

### Bug #NEW-09: Dashboard 统计数据不含阅读记录总数

- 严重程度: **P3（轻微）**
- 影响范围: 管理端 → 数据概览
- 文件: `backend/app/api/student.py` + `frontend/admin/src/views/dashboard/Index.vue`
- 描述: Dashboard 显示了 `total_records` 统计卡片，但 `GET /srms/student/stats` 返回的 `StatsOut` 中 `total_records` 始终为默认值 0，后端未计算该字段
- 修复建议: 在 `get_stats` 中添加阅读记录计数：
  ```python
  total_records = db.query(func.count(ReadingRecord.id)).scalar()
  ```

---

### Bug #NEW-10: 消息分页逻辑问题 — 加载更多时消息可能重复

- 严重程度: **P3（轻微）**
- 影响范围: 学生端 → 讨论详情 → 滚动加载更多
- 文件: `frontend/student/src/views/discussion/Detail.vue`
- 描述: 后端消息按 `sent_at ASC` 排序分页，第 1 页返回最早的消息。但前端首次加载第 1 页后，向上滚动加载第 2 页，将第 2 页消息 prepend 到列表前面。这导致消息顺序错误（第 2 页的消息比第 1 页更新，却显示在上方）
- 修复建议: 后端改为 `sent_at DESC` 排序，前端首次加载后反转显示；或前端改为向下加载更多

---

## 五、测试总结

### 统计

| 类别 | 数量 |
|------|------|
| 已修复 Bug 验证 | 6/6 全部通过 ✅ |
| 新发现 Bug | 10 个 |
| P0（阻塞） | 1 个 |
| P1（严重） | 3 个 |
| P2（一般） | 3 个 |
| P3（轻微） | 3 个 |

### 各模块评估

| 模块 | 状态 | 说明 |
|------|------|------|
| 用户认证 | ✅ 通过 | JWT 流程完整，权限控制正确 |
| 用户管理 | 🔴 阻塞 | 新增用户功能不可用（#NEW-01） |
| 学生管理 | ✅ 通过 | CRUD + 批量导入正常 |
| 阅读记录 | ⚠️ 有问题 | 学生搜索下拉不工作（#NEW-02） |
| 班级讨论 | ⚠️ 有问题 | 学生端无法访问（#NEW-03/04） |
| AI 对话 | ✅ 通过 | SSE 流式实现正确 |
| 排行榜 | ⚠️ 有问题 | 学生端无法访问（#NEW-03） |
| 文件管理 | ⚠️ 有问题 | 路径遍历安全风险（#NEW-07） |
| 数据概览 | ⚠️ 有问题 | 阅读记录统计缺失（#NEW-09） |

### 结论

**❌ 不可上线** — 存在 1 个 P0 Bug 和 3 个 P1 Bug，需修复后重测。

核心问题集中在两个方面：
1. 管理端用户新增功能完全不可用（P0）
2. 学生端与后端的认证体系不匹配，导致排行榜、讨论等多个功能 401 失败（P1 × 3）

建议优先修复 P0 和 P1 问题，P2 安全问题在上线前也应处理。
