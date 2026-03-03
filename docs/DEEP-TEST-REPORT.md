# 深度测试报告 - AI Reading Platform

- 测试日期: 2026-02-26
- 测试工程师: Scout 🔍
- 项目: AI 阅读平台 (ai-reading)
- 测试方法: 后端单元测试 + 前端构建测试 + 依赖安全检查 + API 一致性检查 + 数据库模型检查

---

## 1. 后端单元测试

### 1.1 测试环境
- Python 3.9.6 + pytest 8.4.2
- FastAPI TestClient + SQLite 内存数据库 (StaticPool)
- 测试文件: `backend/tests/` 目录

### 1.2 测试结果总览

| 指标 | 数值 |
|------|------|
| 测试用例总数 | 102 |
| 通过 | 102 |
| 失败 | 0 |
| 执行时间 | 14.83s |
| 警告 | 9 |

### 1.3 测试覆盖模块

| 测试文件 | 覆盖模块 | 用例数 | 状态 |
|----------|----------|--------|------|
| test_user_api.py | 用户登录/注册/搜索/更新/删除/教师班级 | 21 | ✅ 全部通过 |
| test_student_api.py | 学生搜索/创建/更新/删除/统计/学生登录 | 16 | ✅ 全部通过 |
| test_reading_api.py | 阅读记录CRUD/班级报告/标记已读/学生聊天 | 24 | ✅ 全部通过 |
| test_discussion_api.py | 讨论CRUD/置顶/访问码/消息/AI总结 | 24 | ✅ 全部通过 |
| test_other_api.py | 根路由/排行榜/统计/文件管理/AI聊天/批量导入 | 17 | ✅ 全部通过 |

### 1.4 测试场景覆盖

- ✅ 正常流程 (Happy Path): 所有 CRUD 操作正常执行
- ✅ 异常流程: 参数缺失(422)、数据不存在(404)、权限不足(401/403)
- ✅ 边界测试: 空字符串、超范围分数(>100, <0)、重复数据
- ✅ 认证测试: 无 token 访问受保护接口、不同角色权限
- ✅ 业务逻辑: 学号重复检查、用户名重复检查、访问码验证

### 1.5 pytest 警告 (9 条)

| 警告类型 | 数量 | 说明 |
|----------|------|------|
| MovedIn20Warning | 1 | `declarative_base()` 已迁移到 `sqlalchemy.orm.declarative_base()` |
| PydanticDeprecatedSince20 | 7 | Schema 中使用 `class Config` 应改为 `ConfigDict` |
| SAWarning | 1 | `student.py:132` Subquery 应显式传入 `select()` |


---

## 2. 前端构建测试

### 2.1 管理端 (frontend/admin)

- **构建结果: ✅ 成功**
- 构建工具: Vite 7.3.1
- 构建时间: 2.09s
- 模块数: 1539
- 编译错误: 0
- 类型错误: 0

| 警告 | 说明 |
|------|------|
| ⚠️ chunk 过大 | `index-d73fpqrb.js` 1,162.56 kB (gzip: 374.76 kB)，超过 500 kB 限制 |

**建议:** 使用 `dynamic import()` 做代码分割，或配置 `rollupOptions.output.manualChunks` 拆分 Element Plus 等大型依赖。

### 2.2 学生端 (frontend/student)

- **构建结果: ✅ 成功**
- 构建工具: Vite 7.3.1
- 构建时间: 2.12s
- 模块数: 1558
- 编译错误: 0
- 类型错误: 0

| 警告 | 说明 |
|------|------|
| ⚠️ chunk 过大 | `index-Dt3rtNv3.js` 1,162.40 kB (gzip: 374.80 kB)，超过 500 kB 限制 |

**建议:** 同管理端，Element Plus 应按需引入或做 manualChunks 拆分。

---

## 3. 依赖安全检查

### 3.1 前端依赖 (npm audit)

| 项目 | 漏洞数 | 状态 |
|------|--------|------|
| frontend/admin | 0 | ✅ 无漏洞 |
| frontend/student | 0 | ✅ 无漏洞 |

### 3.2 后端依赖 (pip-audit)

**发现 10 个已知漏洞，涉及 5 个包：**

| 包名 | 当前版本 | 漏洞 ID | 修复版本 | 严重程度 |
|------|----------|---------|----------|----------|
| ecdsa | 0.19.1 | GHSA-wj6h-64fc-37mp | - | P2 |
| filelock | 3.19.1 | GHSA-w853-jp5j-5j7f | 3.20.1 | P3 |
| filelock | 3.19.1 | GHSA-qmgc-5h2g-mvrw | 3.20.3 | P3 |
| pip | 21.2.4 | PYSEC-2023-228 | 23.3 | P2 |
| pip | 21.2.4 | GHSA-4xh5-x5gv-qwph | 25.3 | P2 |
| pip | 21.2.4 | GHSA-6vgw-5pg2-w6jp | 26.0 | P2 |
| python-multipart | 0.0.20 | GHSA-wp53-j4wj-2cfg | 0.0.22 | P1 |
| setuptools | 58.0.4 | PYSEC-2022-43012 | 65.5.1 | P2 |
| setuptools | 58.0.4 | PYSEC-2025-49 | 78.1.1 | P2 |
| setuptools | 58.0.4 | GHSA-cx63-2mw6-8hw5 | 70.0.0 | P2 |

**⚠️ 重点关注:**
- `python-multipart 0.0.20` — FastAPI 文件上传依赖，有安全漏洞，建议升级到 ≥0.0.22
- `pip 21.2.4` — 严重过时，建议升级到最新版
- `ecdsa 0.19.1` — python-jose 的依赖，建议评估是否可替换为 PyJWT


---

## 4. API 接口一致性检查

### 4.1 后端路由清单 (共 28 个业务接口)

| 方法 | 路径 | 模块 |
|------|------|------|
| POST | /user/login | 用户管理 |
| POST | /user/register | 用户管理 |
| POST | /user/search | 用户管理 |
| POST | /user/save | 用户管理 |
| DELETE | /user/action | 用户管理 |
| GET | /user/teacher_class | 用户管理 |
| POST | /user/teacher_class | 用户管理 |
| DELETE | /user/teacher_class | 用户管理 |
| POST | /user/bulk_import | 批量导入 |
| POST | /srms/student/search | 学生管理 |
| POST | /srms/student/save | 学生管理 |
| PUT | /srms/student/save | 学生管理 |
| DELETE | /srms/student/delete | 学生管理 |
| GET | /srms/student/stats | 学生管理 |
| POST | /srms/student/login | 学生管理 |
| POST | /srms/student/import | 批量导入 |
| POST | /srms/readingreport/search | 阅读记录 |
| POST | /srms/readingreport/save | 阅读记录 |
| PUT | /srms/readingreport/save | 阅读记录 |
| DELETE | /srms/readingreport/delete | 阅读记录 |
| POST | /srms/class-reports/search | 班级报告 |
| POST | /srms/class-reports/mark-read | 班级报告 |
| POST | /srms/class-reports/batch-mark-read | 班级报告 |
| GET/POST/PUT/DELETE | /srms/discussions/* | 讨论模块 |
| POST/GET | /srms/student-chat/* | 聊天记录 |
| POST | /api/chat | AI 对话 |
| POST | /api/tts | TTS |
| GET/POST | /api/files/* | 文件管理 |
| GET | /api/student-ranking | 排行榜 |
| GET | /api/usage-ranking | 排行榜 |
| GET | /api/stats/reading-by-grade | 统计 |
| GET | /api/stats/book-scores | 统计 |

### 4.2 前端 → 后端 API 匹配结果

#### 管理端 (admin) API 调用

| 前端调用 | 后端路由 | 匹配 |
|----------|----------|------|
| POST /user/login | POST /user/login | ✅ |
| POST /user/register | POST /user/register | ✅ |
| POST /user/search | POST /user/search | ✅ |
| POST /user/save | POST /user/save | ✅ |
| DELETE /user/action?user_id= | DELETE /user/action | ✅ |
| GET /user/teacher_class?teacher_id= | GET /user/teacher_class | ✅ |
| POST /user/teacher_class | POST /user/teacher_class | ✅ |
| DELETE /user/teacher_class?class_id= | DELETE /user/teacher_class | ✅ |
| POST /user/bulk_import | POST /user/bulk_import | ✅ |
| POST /srms/student/search | POST /srms/student/search | ✅ |
| POST /srms/student/save | POST /srms/student/save | ✅ |
| PUT /srms/student/save | PUT /srms/student/save | ✅ |
| DELETE /srms/student/delete?student_id= | DELETE /srms/student/delete | ✅ |
| POST /srms/student/import | POST /srms/student/import | ✅ |
| GET /srms/student/stats | GET /srms/student/stats | ✅ |
| POST /srms/readingreport/search | POST /srms/readingreport/search | ✅ |
| POST /srms/readingreport/save | POST /srms/readingreport/save | ✅ |
| PUT /srms/readingreport/save | PUT /srms/readingreport/save | ✅ |
| DELETE /srms/readingreport/delete?record_id= | DELETE /srms/readingreport/delete | ✅ |
| POST /srms/class-reports/search | POST /srms/class-reports/search | ✅ |
| POST /srms/class-reports/mark-read?record_id= | POST /srms/class-reports/mark-read | ✅ |
| POST /srms/class-reports/batch-mark-read | POST /srms/class-reports/batch-mark-read | ✅ |
| GET /srms/student-chat/by-student | GET /srms/student-chat/by-student | ✅ |
| GET/POST/PUT/DELETE /srms/discussions/* | 讨论模块全部路由 | ✅ |
| GET /api/student-ranking | GET /api/student-ranking | ✅ |
| GET /api/usage-ranking | GET /api/usage-ranking | ✅ |
| GET /api/stats/reading-by-grade | GET /api/stats/reading-by-grade | ✅ |
| GET /api/stats/book-scores | GET /api/stats/book-scores | ✅ |
| POST /api/files/upload | POST /api/files/upload | ✅ |
| GET /api/files/list | GET /api/files/list | ✅ |

#### 学生端 (student) API 调用

| 前端调用 | 后端路由 | 匹配 |
|----------|----------|------|
| POST /srms/student/login | POST /srms/student/login | ✅ |
| POST /api/chat (fetch SSE) | POST /api/chat | ✅ |
| POST /srms/student-chat/add | POST /srms/student-chat/add | ✅ |
| GET /srms/student-chat/by-student | GET /srms/student-chat/by-student | ✅ |
| GET /api/student-ranking | GET /api/student-ranking | ✅ |
| GET /api/usage-ranking | GET /api/usage-ranking | ✅ |
| POST /srms/discussions/ | POST /srms/discussions/ | ✅ |
| GET /srms/discussions/ | GET /srms/discussions/ | ✅ |
| GET /srms/discussions/{id} | GET /srms/discussions/{id} | ✅ |
| GET /srms/discussions/{id}/messages | GET /srms/discussions/{id}/messages | ✅ |
| POST /srms/discussions/{id}/messages?sender_id= | POST /srms/discussions/{id}/messages | ✅ |
| POST /srms/discussions/{id}/verify | POST /srms/discussions/{id}/verify | ✅ |

### 4.3 一致性结论

- ✅ **所有前端 API 调用路径与后端路由完全匹配**
- ✅ 请求方法 (GET/POST/PUT/DELETE) 一致
- ✅ Query 参数名一致 (user_id, teacher_id, class_id, student_id, record_id, sender_id 等)
- ✅ Request Body 字段名与 Pydantic Schema 一致

### 4.4 发现的问题

| # | 问题 | 严重程度 | 说明 |
|---|------|----------|------|
| 1 | 后端 `POST /api/tts` 无前端调用 | P3 | 预留接口，前端未接入，不影响功能 |
| 2 | 后端 `POST /srms/discussions/{id}/summarize` 无前端调用 | P3 | AI 总结预留接口，前端未接入 |
| 3 | 后端 `GET /srms/student-chat/by-chat` 无前端调用 | P3 | 按 chat_id 查询接口，前端未使用 |
| 4 | 学生端创建讨论需要认证但未传 token | P2 | student 的 request.js 没有 token 拦截器，创建讨论接口需要 `get_current_user` |


---

## 5. 数据库模型检查

### 5.1 Migration 脚本

- **状态: ⚠️ 无 migration 脚本**
- `backend/migrations/` 目录存在但为空
- 已安装 alembic 1.16.5，但未初始化配置
- 当前依赖 `Base.metadata.create_all()` 自动建表

**风险:** 生产环境数据库结构变更无法追踪，字段修改可能导致数据丢失。建议尽快初始化 alembic 并生成 migration。

### 5.2 模型字段审查

#### SysUser (sys_user)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| username | String(50) UNIQUE | No | ✅ |
| password | String(255) | No | ✅ bcrypt hash 长度足够 |
| name | String(50) | No | ✅ |
| class_name | String(50) | Yes (default="") | ✅ |
| role | Integer | Yes (default=2) | ⚠️ 建议加 CheckConstraint 限制 0-3 |
| is_active | Boolean | Yes (default=True) | ✅ |
| created_at | DateTime | Yes | ⚠️ 使用 `datetime.now` 而非 `datetime.utcnow` 或 `func.now()` |
| updated_at | DateTime | Yes | ⚠️ 同上 |

#### Student (student)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| student_no | String(50) UNIQUE | No | ✅ |
| account | String(50) | Yes (default="") | ✅ |
| name | String(50) | No | ✅ |
| grade | String(20) | Yes (default="") | ✅ |
| class_name | String(50) | Yes (default="") | ✅ |
| created_at / updated_at | DateTime | Yes | ⚠️ 同上时间问题 |

#### ReadingRecord (reading_record)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| student_id | Integer FK | No | ✅ CASCADE 删除 |
| book_name | String(200) | No | ✅ |
| report | Text | Yes (default="") | ✅ |
| score | Float | Yes (default=0) | ⚠️ 建议用 Numeric(5,2) 避免浮点精度问题 |
| chat_id | String(100) | Yes | ✅ |
| is_read | Boolean | Yes (default=False) | ✅ |
| reader | String(50) | Yes | ✅ |
| reading_time | DateTime | Yes | ✅ |

#### ClassDiscussion (class_discussion)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| title | String(200) | No | ✅ |
| description | Text | Yes | ✅ |
| creator_id | Integer FK | Yes | ✅ SET NULL 删除 |
| grade | String(20) | Yes | ✅ |
| class_name | String(50) | Yes | ✅ |
| mode | Integer | Yes (default=0) | ⚠️ 建议加 CheckConstraint 限制 0-2 |
| is_public | Boolean | Yes (default=True) | ✅ |
| access_code | String(4) | Yes | ✅ |
| ai_summary | Text | Yes | ✅ |
| story_tags | JSON | Yes | ✅ |
| is_pinned | Boolean | Yes (default=False) | ✅ |

#### DiscussionMessage (discussion_message)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| discussion_id | Integer FK | No | ✅ CASCADE 删除 |
| sender_id | Integer FK(student.id) | Yes | ✅ SET NULL |
| content | Text | No | ✅ |
| msg_type | String(20) | Yes (default="text") | ✅ |
| stance | String(50) | Yes | ✅ |
| sent_at | DateTime | Yes | ⚠️ 同上时间问题 |

#### TeacherClass (teacher_class)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| teacher_id | Integer FK | No | ✅ CASCADE |
| grade | String(20) | No | ✅ |
| class_num | String(20) | No | ✅ |
| class_name | String(50) | No | ✅ |
| is_primary | Boolean | Yes (default=False) | ✅ |
| UniqueConstraint | (teacher_id, grade, class_num) | - | ✅ 防重复 |

#### StudentChat (student_chat)

| 字段 | 类型 | Nullable | 评价 |
|------|------|----------|------|
| id | Integer PK | No | ✅ |
| student_id | Integer FK | No | ✅ CASCADE |
| chat_id | String(100) | No | ✅ |
| app_id | String(100) | Yes | ✅ |
| title | String(200) | Yes | ✅ |
| UniqueConstraint | (student_id, chat_id) | - | ✅ 防重复 |

### 5.3 模型问题汇总

| # | 问题 | 严重程度 | 建议 |
|---|------|----------|------|
| 1 | 所有 `created_at`/`updated_at` 使用 `datetime.now` | P2 | 改用 `func.now()` (server_default) 或 `datetime.utcnow`，避免时区问题 |
| 2 | `role` 字段无约束 | P3 | 添加 `CheckConstraint('role >= 0 AND role <= 3')` |
| 3 | `mode` 字段无约束 | P3 | 添加 `CheckConstraint('mode >= 0 AND mode <= 2')` |
| 4 | `score` 使用 Float | P3 | 建议改为 `Numeric(5,2)` 避免浮点精度问题 |
| 5 | 无 migration 脚本 | P1 | 初始化 alembic，生成初始 migration |
| 6 | 无索引优化 | P2 | `reading_record.student_id`、`discussion_message.discussion_id` 等外键建议显式加索引 |


---

## 6. 安全问题汇总

| # | 问题 | 严重程度 | 位置 | 说明 |
|---|------|----------|------|------|
| 1 | SECRET_KEY 硬编码默认值 | P0 | backend/app/core/config.py | `ai-reading-secret-key-change-in-production` 作为默认值，生产环境若未设置环境变量将使用此弱密钥 |
| 2 | DB_PASS 硬编码默认值 | P1 | backend/app/core/config.py | 默认密码 `123456`，生产环境风险 |
| 3 | AI_API_KEY 明文存储在 .env | P2 | backend/.env | `sk-99514d84...` 明文存储，应加入 .gitignore |
| 4 | CORS 允许所有来源 | P2 | backend/main.py | `allow_origins=["*"]` 生产环境应限制为具体域名 |
| 5 | python-multipart 漏洞 | P1 | requirements | 版本 0.0.20 有已知安全漏洞，影响文件上传功能 |
| 6 | 学生端无 token 认证 | P2 | frontend/student/src/utils/request.js | request 拦截器未携带 token，但部分接口（如创建讨论）需要认证 |

---

## 7. 代码质量警告

| # | 问题 | 位置 | 说明 |
|---|------|------|------|
| 1 | Pydantic V2 废弃写法 | backend/app/schemas/schemas.py | 7 处使用 `class Config` 应改为 `model_config = ConfigDict(from_attributes=True)` |
| 2 | SQLAlchemy 2.0 废弃写法 | backend/app/core/database.py | `declarative_base()` 应改为 `from sqlalchemy.orm import DeclarativeBase` |
| 3 | Subquery 用法警告 | backend/app/api/student.py:132 | 应显式传入 `select()` 而非 Subquery 对象 |
| 4 | 前端 chunk 过大 | frontend/admin & student | 主 JS bundle 超过 1.1MB，应做代码分割 |

---

## 8. 测试总结

### 整体评估

| 维度 | 评分 | 说明 |
|------|------|------|
| 功能完整性 | ⭐⭐⭐⭐ | 所有 102 个 API 测试通过，CRUD 流程完整 |
| 前端构建 | ⭐⭐⭐⭐ | 两端均构建成功，无编译错误 |
| API 一致性 | ⭐⭐⭐⭐⭐ | 前后端路由完全匹配 |
| 依赖安全 | ⭐⭐⭐ | 前端无漏洞，后端 10 个已知漏洞需修复 |
| 数据库设计 | ⭐⭐⭐ | 结构合理但缺少 migration、约束和索引 |
| 安全性 | ⭐⭐ | SECRET_KEY 硬编码、CORS 全开、密码默认值等问题 |

### 上线建议

**当前状态: ⚠️ 需修复后重测**

必须修复 (阻塞上线):
1. P0: SECRET_KEY 必须使用强随机密钥，不能有硬编码默认值
2. P1: 升级 python-multipart 到 ≥0.0.22
3. P1: 初始化 alembic migration

建议修复 (不阻塞但应尽快):
4. P2: CORS 限制具体域名
5. P2: 所有 datetime 字段改用 server_default
6. P2: 升级 pip、setuptools 等过时依赖
7. P2: 学生端认证机制完善
8. P3: Pydantic/SQLAlchemy 废弃写法更新
9. P3: 前端代码分割优化 bundle 大小

---

*报告生成时间: 2026-02-26 08:50 CST*
*测试工具: pytest 8.4.2 / Vite 7.3.1 / npm audit / pip-audit 2.9.0*
