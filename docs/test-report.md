# 测试报告: AI Reading Platform v1.0.0

## 概要
- 测试日期: 2026-02-27
- 测试环境: 线上 (http://121.41.87.115)
- 测试执行人: Scout
- 报告状态: ⚠️ 有条件通过

## 测试范围
- API 接口测试 (34 项)
- 前端构建检查
- 安全测试 (认证、SQL注入、XSS、越权)
- 基础设施检查

---

## Bug 列表

### P0 阻塞 (1)

#### BUG-001: AI 对话接口无认证保护，可被任意调用消耗 API 额度
- 接口: `POST /api/chat`
- 复现: `curl -X POST http://121.41.87.115/api/chat -H "Content-Type: application/json" -d '{"message":"hello","chat_id":"test","app_id":"test"}'`
- 预期: 返回 401 未认证
- 实际: 直接调用 DeepSeek API 返回 AI 回复（流式），无任何认证检查
- 影响: 任何人可无限调用，消耗 DeepSeek API 额度（付费资源），可被恶意刷量
- 指派给: Forge

### P1 严重 (3)

#### BUG-002: XSS 存储型漏洞 — 讨论标题/内容未过滤
- 接口: `POST /srms/discussions/`
- 复现: 创建讨论时 title 传入 `<script>alert(1)</script>`，后端原样存储并返回
- 预期: 后端应过滤/转义 HTML 标签
- 实际: `{"id":2,"title":"<script>alert(1)</script>",...}` 原样存储
- 影响: 如前端未做转义，可导致 XSS 攻击，窃取用户 cookie/token
- 指派给: Forge

#### BUG-003: 排行榜/统计接口无认证，泄露学生信息
- 接口: `GET /api/student-ranking`, `GET /api/usage-ranking`, `GET /api/stats/*`
- 复现: `curl http://121.41.87.115/api/student-ranking` — 无需任何认证
- 预期: 至少需要登录才能查看
- 实际: 返回学生姓名、学号、年级、班级等个人信息
- 影响: 学生个人信息泄露，违反数据保护要求
- 指派给: Forge

#### BUG-004: 学生聊天记录接口无认证，可遍历查看任意学生对话
- 接口: `GET /srms/student-chat/by-student?student_id=1`
- 复现: `curl http://121.41.87.115/srms/student-chat/by-student?student_id=1`
- 预期: 需要认证，且只能查看自己的记录
- 实际: 无需认证，传入任意 student_id 即可查看该学生所有聊天记录
- 影响: 学生隐私泄露，可被遍历爬取
- 指派给: Forge

### P2 一般 (4)

#### BUG-005: 讨论列表接口无认证保护
- 接口: `GET /srms/discussions/`
- 复现: `curl http://121.41.87.115/srms/discussions/`
- 预期: 需要认证
- 实际: 无需认证即可获取所有讨论列表
- 指派给: Forge

#### BUG-006: 后端容器健康检查持续失败 (FailingStreak: 2408)
- 复现: `docker inspect ai-reading-backend --format="{{json .State.Health}}"`
- 原因: 容器内无 curl 命令，healthcheck 配置使用了 curl
- 实际: 容器状态显示 unhealthy，虽不影响运行但影响监控告警
- 建议: 改用 `python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"` 或安装 curl
- 指派给: Forge

#### BUG-007: 排行榜 limit 参数未校验边界值
- 接口: `GET /api/student-ranking?limit=-1` 和 `?limit=999999`
- 复现: 传入负数或超大值均正常返回
- 预期: 应限制 limit 范围（如 1-100），负数应拒绝
- 影响: 超大 limit 可能导致数据库查询性能问题
- 指派给: Forge

#### BUG-008: 后端 SQLAlchemy 警告 — Subquery 用法不规范
- 日志: `SAWarning: Coercing Subquery object into a select() for use in IN()`
- 位置: `/app/app/api/student.py:132`
- 影响: 当前不影响功能，但未来 SQLAlchemy 版本可能不兼容
- 指派给: Forge

### P3 轻微 (2)

#### BUG-009: 前端构建 chunk 过大警告
- 两端构建均提示 element-plus chunk > 600kB (1042kB)
- 建议: 使用动态 import 或 manualChunks 拆分 element-plus
- 影响: 首屏加载较慢，尤其移动端
- 指派给: Pixel

#### BUG-010: 注册接口需要认证才能调用
- 接口: `POST /user/register` 返回 `{"detail":"Not authenticated"}`
- 说明: 如果设计上只允许管理员创建用户，这是正确的；但如果需要开放注册则是 bug
- 需确认: 产品需求是否需要开放注册
- 指派给: Luna 确认

---

## 测试执行结果

### API 认证安全矩阵

| 接口 | 需认证 | 实际 | 状态 |
|------|--------|------|------|
| POST /user/login | 否 | 否 | ✅ |
| POST /user/register | 是 | 是 | ✅ |
| POST /user/search | 是 | 是 | ✅ |
| POST /srms/student/search | 是 | 是 | ✅ |
| POST /srms/student/login | 否 | 否 | ✅ |
| DELETE /user/action | 是 | 是 | ✅ |
| DELETE /srms/student/delete | 是 | 是 | ✅ |
| POST /srms/readingreport/search | 是 | 是 | ✅ |
| POST /srms/class-reports/search | 是 | 是 | ✅ |
| POST /api/files/list | 是 | 是 | ✅ |
| POST /api/chat | **应是** | **否** | ❌ P0 |
| GET /api/student-ranking | **应是** | **否** | ❌ P1 |
| GET /api/usage-ranking | **应是** | **否** | ❌ P1 |
| GET /api/stats/* | **应是** | **否** | ❌ P1 |
| GET /srms/student-chat/by-student | **应是** | **否** | ❌ P1 |
| GET /srms/discussions/ | **应是** | **否** | ❌ P2 |
| POST /srms/discussions/ | 是 | 是 | ✅ |

### 安全测试结果

| 测试项 | 结果 | 状态 |
|--------|------|------|
| SQL 注入 (登录) | 被正确拒绝 | ✅ |
| SQL 注入 (排行榜) | 参数类型校验拦截 | ✅ |
| 伪造 JWT Token | 被正确拒绝 | ✅ |
| 空参数登录 | 返回字段校验错误 | ✅ |
| 错误密码登录 | 返回"账号或密码错误" | ✅ |
| XSS 存储 (讨论) | **未过滤，原样存储** | ❌ P1 |
| 未认证删除操作 | 被正确拒绝 | ✅ |

### 前端构建

| 项目 | 结果 | 耗时 | 状态 |
|------|------|------|------|
| Student 前端 | 构建成功 | 1.81s | ✅ (1 warning) |
| Admin 前端 | 构建成功 | 1.84s | ✅ (1 warning) |

### 基础设施

| 项目 | 状态 |
|------|------|
| 学生端页面 (/) | ✅ 200 |
| 管理端页面 (/admin/) | ✅ 200 |
| JS/CSS 资源加载 | ✅ 正常 |
| 后端 API 响应 | ✅ 正常 |
| 后端容器健康检查 | ❌ unhealthy (curl 缺失) |
| Nginx 代理 | ✅ 正常 |

---

## Bug 统计

| 严重程度 | 数量 | 详情 |
|----------|------|------|
| P0 阻塞 | 1 | AI对话无认证 |
| P1 严重 | 3 | XSS、排行榜泄露、聊天记录泄露 |
| P2 一般 | 4 | 讨论无认证、健康检查、参数校验、SA警告 |
| P3 轻微 | 2 | chunk过大、注册需确认 |

## 质量门禁

| 门禁项 | 标准 | 实际 | 状态 |
|--------|------|------|------|
| P0 Bug = 0 | 0 | 1 | ❌ |
| P1 Bug ≤ 2 | 2 | 3 | ❌ |
| 安全无高危 | 0 | 2 (无认证+XSS) | ❌ |
| 前端构建 | 通过 | 通过 | ✅ |
| API 基本功能 | 正常 | 正常 | ✅ |

## 结论

❌ **不建议当前版本直接面向公网开放使用**

核心问题：6 个接口缺少认证保护，其中 AI 对话接口（P0）可被任意调用消耗付费 API 额度。排行榜和聊天记录接口泄露学生个人信息。讨论区存在存储型 XSS 风险。

**优先修复顺序：**
1. 🔴 `/api/chat` 加认证 — 止血（每次调用都在烧钱）
2. 🔴 排行榜 + 聊天记录接口加认证 — 保护学生隐私
3. 🟡 讨论区 XSS 过滤 — 防攻击
4. 🟡 容器健康检查修复 — 运维可观测性
