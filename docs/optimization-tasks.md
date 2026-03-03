# AI 智慧阅读平台 — 优化任务分配表

> 编制人：Luna（产品经理）  
> 编制日期：2026-02-27  
> 任务来源：产品体验审查报告（70 个优化点）  
> 负责人说明：Forge = 后端开发，Pixel = 前端开发，协作 = 两者配合

---

## P0 — 必须立即修复（阻塞核心功能 / 安全漏洞）

### P0-01：讨论相关接口鉴权缺失（#35 #36 #37）

- 负责人：**Forge**
- 预估工作量：**0.5 天**
- 涉及文件：`backend/app/api/discussion.py`、`backend/app/api/reading.py`

**具体方案：**

1. `discussion.py` — `list_discussions` 接口：
   - 当前：无任何鉴权依赖
   - 改为：添加可选鉴权。公开讨论任何人可见，私有讨论需要登录后才返回
   - 代码：添加一个 `get_optional_user` 依赖（token 存在则解析，不存在返回 None），私有讨论在未登录时不返回 `description` 和 `access_code`

2. `discussion.py` — `get_discussion` 接口：
   - 当前：无鉴权，直接返回完整讨论信息（含私有讨论的所有字段）
   - 改为：添加鉴权。私有讨论未验证访问码前，只返回 `id`、`title`、`is_public`、`mode`
   - 新增字段 `verified: bool` 标识是否已验证

3. `discussion.py` — `send_message` 接口：
   - 当前：`sender_id` 通过 URL query param 传入，可伪造
   - 改为：添加 `Depends(get_current_student)`，从 JWT token 中获取 `student_id` 作为 `sender_id`
   - 删除 `sender_id: int = Query(...)` 参数
   - 前端配合：`student/src/api/index.js` 的 `sendMessage` 函数删除 `sender_id` 参数

4. `reading.py` — `student-chat/add` 接口：
   - 当前：无鉴权
   - 改为：添加 `Depends(get_current_student)`，从 token 获取 `student_id`

```python
# discussion.py send_message 改动示例
@router.post("/{discussion_id}/messages", response_model=MessageOut)
def send_message(
    discussion_id: int,
    req: MessageCreate,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),  # 替换 sender_id 参数
):
    sender_id = current_student.id  # 从 token 获取
    # ... 其余逻辑不变
```

---

### P0-02：学生端 401 Token 过期未处理（#49）

- 负责人：**Pixel**
- 预估工作量：**0.5 天**
- 涉及文件：`frontend/student/src/utils/request.js`、`frontend/student/src/store/student.js`

**具体方案：**

1. `request.js` 的 error 拦截器中添加 401 处理：

```javascript
api.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const status = err.response?.status
    const msg = err.response?.data?.detail || '请求失败'
    
    if (status === 401) {
      // Token 过期，清除登录状态并跳转
      const { useStudentStore } = require('../store/student')
      const store = useStudentStore()
      store.logout()
      ElMessage.warning('登录已过期，请重新登录')
      window.location.href = '/login'
      return Promise.reject(err)
    }
    
    ElMessage.error(msg)
    return Promise.reject(err)
  }
)
```

2. 注意：使用 `window.location.href` 而非 `router.push`，因为 axios 拦截器中无法直接访问 router 实例。或者改为导出 router 实例后引入。

---

### P0-03：删除操作权限校验（#39）

- 负责人：**Forge**
- 预估工作量：**0.5 天**
- 涉及文件：`backend/app/api/student.py`、`backend/app/api/reading.py`

**具体方案：**

1. `student.py` — `delete_student`：
   - 教师角色（role=2）只能删除自己管理班级的学生
   - 添加班级过滤校验：

```python
@router.delete("/delete")
def delete_student(student_id: int, db: Session = Depends(get_db), current_user: SysUser = Depends(get_current_user)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    # 教师只能删除自己班级的学生
    if current_user.role == 2:
        class_filter = get_teacher_class_filter(db, current_user)
        if class_filter is not None:
            if (student.grade, student.class_name) not in class_filter:
                raise HTTPException(status_code=403, detail="无权操作该学生")
    db.delete(student)
    db.commit()
    return {"message": "删除成功"}
```

2. `reading.py` — `delete_record`：同理，教师只能删除自己班级学生的阅读记录
3. `reading.py` — `update_record`：同理添加权限校验

---
### P0-04：SECRET_KEY 生产环境固化（#40）

- 负责人：**Forge**
- 预估工作量：**0.5 小时**
- 涉及文件：`backend/app/core/config.py`、项目根目录 `.env.example`

**具体方案：**

1. 在 `.env.example` 中明确标注 `SECRET_KEY` 必须设置：
```
# 必须设置！否则每次重启所有用户 token 失效
SECRET_KEY=your-fixed-secret-key-here
```

2. `config.py` 中添加启动警告：
```python
import warnings

if not os.getenv("SECRET_KEY"):
    warnings.warn(
        "⚠️ SECRET_KEY 未通过环境变量设置，使用随机密钥。"
        "生产环境必须设置固定的 SECRET_KEY，否则重启后所有 token 失效！",
        RuntimeWarning,
    )
```

3. 在 `main.py` 启动时打印日志提醒：
```python
if settings.SECRET_KEY == _DEFAULT_SECRET_KEY:
    logger.warning("SECRET_KEY 使用随机值，生产环境请通过环境变量设置固定密钥")
```

---

## P1 — 重要优化（显著提升体验和安全性）

### P1-01：全局异常处理器 + 请求限流（#46 #47）

- 负责人：**Forge**
- 预估工作量：**1 天**
- 涉及文件：`backend/main.py`，新建 `backend/app/core/middleware.py`

**具体方案：**

1. 全局异常处理器：
```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"未处理异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误，请稍后重试"},
    )
```

2. AI 对话限流（使用 slowapi）：
```bash
pip install slowapi
```
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

# ai_chat.py
@router.post("/chat")
@limiter.limit("20/minute")  # 每分钟最多 20 次
async def ai_chat(request: Request, ...):
```

---

### P1-02：学生列表 N+1 查询优化（#41）

- 负责人：**Forge**
- 预估工作量：**0.5 天**
- 涉及文件：`backend/app/api/student.py`

**具体方案：**

将逐条查询改为子查询 JOIN：

```python
from sqlalchemy import func, outerjoin

# 子查询：每个学生的阅读统计
reading_stats = (
    db.query(
        ReadingRecord.student_id,
        func.count(ReadingRecord.id).label("reading_count"),
        func.coalesce(func.sum(ReadingRecord.score), 0).label("total_score"),
    )
    .group_by(ReadingRecord.student_id)
    .subquery()
)

# 主查询 LEFT JOIN 统计
query = (
    db.query(Student, reading_stats.c.reading_count, reading_stats.c.total_score)
    .outerjoin(reading_stats, Student.id == reading_stats.c.student_id)
)
# ... 应用过滤条件后
for s, count, score in records:
    out = StudentOut.model_validate(s)
    out.reading_count = count or 0
    out.total_score = float(score or 0)
    items.append(out)
```

---

### P1-03：数据库索引优化（#42）

- 负责人：**Forge**
- 预估工作量：**0.5 小时**
- 涉及文件：`backend/app/models/student.py`、`backend/app/models/discussion.py`

**具体方案：**

```python
# student.py - Student 模型
grade = Column(String(20), default="", index=True, comment="年级")
class_name = Column(String(50), default="", index=True, comment="班级")

# student.py - ReadingRecord 模型
student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, index=True)

# discussion.py - DiscussionMessage 模型
discussion_id = Column(Integer, ForeignKey("class_discussion.id", ondelete="CASCADE"), nullable=False, index=True)
```

注意：`chat_message.chat_id` 已有索引，无需改动。添加索引后需要执行数据库迁移（或重建表）。

---

### P1-04：批量导入增强（#44 #45）

- 负责人：**Forge**
- 预估工作量：**1 天**
- 涉及文件：`backend/app/api/bulk_import.py`

**具体方案：**

1. 添加数据校验：
```python
import re

def validate_student_row(mapped: dict, row_num: int) -> str | None:
    """校验单行数据，返回错误信息或 None"""
    if not mapped.get("student_no"):
        return f"第{row_num}行：学号不能为空"
    if not mapped.get("name"):
        return f"第{row_num}行：姓名不能为空"
    if len(mapped.get("name", "")) > 50:
        return f"第{row_num}行：姓名超过50字符"
    if mapped.get("student_no") and not re.match(r'^[A-Za-z0-9]{1,50}$', mapped["student_no"]):
        return f"第{row_num}行：学号格式不正确（仅支持字母和数字）"
    return None
```

2. 返回详细错误列表：
```python
return {
    "message": f"导入完成：成功 {created} 条，跳过 {skipped} 条",
    "created": created,
    "skipped": skipped,
    "errors": errors,  # ["第3行：学号已存在", "第7行：姓名不能为空"]
}
```

3. 前端配合（Pixel）：导入后弹窗显示结果明细，失败行高亮显示原因。

---

### P1-05：排行榜接口安全加固（#38）

- 负责人：**Forge**
- 预估工作量：**0.5 小时**
- 涉及文件：`backend/app/api/ranking.py`

**具体方案：**

从返回数据中移除 `student_no` 字段：

```python
return [
    {
        "rank": i + 1,
        "name": r.name,
        # "student_no": r.student_no,  # 删除此行
        "grade": r.grade,
        "class_name": r.class_name,
        "record_count": r.record_count,
        "total_score": float(r.total_score),
    }
    for i, r in enumerate(results)
]
```

两个排行接口都需要改。前端无需改动（学生端 Home.vue 没有显示学号）。

---

### P1-06：前端参数与后端 Schema 对齐（#50）

- 负责人：**协作**
- 预估工作量：**0.5 天**
- 涉及文件：`frontend/student/src/api/index.js`、`backend/app/schemas/schemas.py`

**具体方案：**

方案 A（推荐，改前端）：前端 `chatSSE` 中将 `messages` 改为 `history`：
```javascript
if (messages && messages.length) {
    body.history = messages  // 原来是 body.messages
}
```

方案 B（改后端）：后端 `AIChatRequest` 中将 `history` 改为 `messages`。但 `messages` 容易与 AI API 的 messages 混淆，不推荐。

---

### P1-07：讨论详情私有信息保护（#53）

- 负责人：**协作**
- 预估工作量：**0.5 天**
- 涉及文件：`backend/app/api/discussion.py`、`frontend/student/src/views/discussion/Detail.vue`

**具体方案：**

后端（Forge）：`get_discussion` 接口对私有讨论返回精简信息：
```python
@router.get("/{discussion_id}", response_model=DiscussionOut)
def get_discussion(discussion_id: int, db: Session = Depends(get_db)):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    if not d.is_public:
        # 未验证时只返回基本信息
        return DiscussionOut(
            id=d.id, title=d.title, is_public=False, mode=d.mode,
            description="", ai_summary="", grade=d.grade, class_name=d.class_name,
            story_tags=[], is_pinned=d.is_pinned, creator_name="",
        )
    # 公开讨论返回完整信息
    # ... 原有逻辑
```

前端（Pixel）：`Detail.vue` 的 `loadDetail` 逻辑不变，但后端已保护了敏感字段。

---

### P1-08：管理端 Dashboard 数据可视化（#56 + 原 #10）

- 负责人：**Pixel**
- 预估工作量：**2 天**
- 涉及文件：`frontend/admin/src/views/dashboard/Index.vue`，新增 ECharts 依赖

**具体方案：**

1. 安装 ECharts：`npm install echarts vue-echarts`

2. 在 Dashboard 中新增三个图表区域：
   - 各年级阅读量柱状图（调用已有的 `getReadingByGrade` 接口）
   - 近 30 天阅读趋势折线图（需后端新增接口 `GET /api/stats/reading-trend`）
   - 各智能体使用占比饼图（需后端新增接口 `GET /api/stats/agent-usage`）

3. 后端配合（Forge）新增两个统计接口：
   - `GET /api/stats/reading-trend?days=30` — 返回每日阅读记录数
   - `GET /api/stats/agent-usage` — 返回各 app_id 的对话数量

---

### P1-09：管理端聊天详情 Markdown 渲染（#57）

- 负责人：**Pixel**
- 预估工作量：**0.5 天**
- 涉及文件：`frontend/admin/src/views/chat/Index.vue`

**具体方案：**

1. 安装依赖（如果管理端还没有）：`npm install marked dompurify`
2. AI 消息气泡改用 `v-html` + `marked` 渲染：
```vue
<div v-if="msg.role === 'assistant'" class="chat-bubble-text markdown-body" v-html="renderMarkdown(msg.content)"></div>
<div v-else class="chat-bubble-text">{{ msg.content }}</div>
```
3. 复用学生端的 Markdown 样式。

---

### P1-10：管理端班级筛选动态化（#58）

- 负责人：**协作**
- 预估工作量：**1 天**
- 涉及文件：`backend/app/api/student.py`、`frontend/admin/src/views/student/Index.vue`、`frontend/admin/src/views/discussion/Index.vue`

**具体方案：**

后端（Forge）新增接口：
```python
@router.get("/options")
def get_filter_options(db: Session = Depends(get_db), current_user: SysUser = Depends(get_current_user)):
    """获取年级和班级的可选值列表"""
    query = db.query(Student)
    query = apply_class_filter(query, current_user, db)
    grades = [r[0] for r in query.with_entities(Student.grade).distinct().all() if r[0]]
    classes = [r[0] for r in query.with_entities(Student.class_name).distinct().all() if r[0]]
    return {"grades": sorted(grades), "classes": sorted(classes)}
```

前端（Pixel）：
- 页面 `onMounted` 时调用此接口获取选项
- 替换硬编码的 `classOptions` 和年级 1-9 循环
- 讨论创建弹窗的年级/班级也改为下拉选择

---
### P1-11：管理端报告"查看全文"功能（#59）

- 负责人：**Pixel**
- 预估工作量：**0.5 天**
- 涉及文件：`frontend/admin/src/views/reading/Reports.vue`

**具体方案：**

在报告列表中添加展开/收起功能：

```vue
<el-table-column label="报告" min-width="200">
  <template #default="{ row }">
    <div v-if="row._expanded" class="report-full">
      {{ row.report || '暂无报告' }}
      <a class="toggle-link" @click="row._expanded = false">收起</a>
    </div>
    <div v-else>
      <span class="report-text">{{ row.report || '暂无报告' }}</span>
      <a v-if="row.report && row.report.length > 80" class="toggle-link" @click="row._expanded = true">查看全文</a>
    </div>
  </template>
</el-table-column>
```

或者改为点击后弹出 Drawer 展示完整报告内容（推荐，体验更好）。

---

### P1-12：管理端讨论消息删除功能（#60）

- 负责人：**协作**
- 预估工作量：**1 天**
- 涉及文件：`backend/app/api/discussion.py`、`frontend/admin/src/views/discussion/Index.vue`

**具体方案：**

后端（Forge）新增消息删除接口：
```python
@router.delete("/{discussion_id}/messages/{message_id}")
def delete_message(
    discussion_id: int,
    message_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    msg = db.query(DiscussionMessage).filter(
        DiscussionMessage.id == message_id,
        DiscussionMessage.discussion_id == discussion_id,
    ).first()
    if not msg:
        raise HTTPException(status_code=404, detail="消息不存在")
    db.delete(msg)
    db.commit()
    return {"message": "删除成功"}
```

前端（Pixel）：在管理端讨论详情弹窗的每条消息旁加"删除"按钮（带确认弹窗）。

---

### P1-13：管理端数据导出功能（#61）

- 负责人：**协作**
- 预估工作量：**2 天**
- 涉及文件：新建 `backend/app/api/export.py`、多个管理端页面

**具体方案：**

后端（Forge）新增导出接口：
```python
# export.py
from fastapi.responses import StreamingResponse
import io, openpyxl

@router.get("/export/students")
def export_students(db: Session = Depends(get_db), current_user: SysUser = Depends(get_current_user)):
    students = db.query(Student).all()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["学号", "姓名", "年级", "班级", "阅读数", "总分"])
    for s in students:
        ws.append([s.student_no, s.name, s.grade, s.class_name, ...])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                             headers={"Content-Disposition": "attachment; filename=students.xlsx"})
```

类似地新增：`/export/reading-records`、`/export/reports`

前端（Pixel）：在学生管理、阅读记录、报告页面的工具栏加"导出 Excel"按钮。

---

### P1-14：路由守卫增强 + 页面 Title 设置（#51 #62）

- 负责人：**Pixel**
- 预估工作量：**0.5 天**
- 涉及文件：`frontend/student/src/router/index.js`、`frontend/admin/src/router/index.js`

**具体方案：**

1. 路由守卫增加 token 有效性检查（检查 JWT 过期时间）：
```javascript
function isTokenExpired(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    return payload.exp * 1000 < Date.now()
  } catch {
    return true
  }
}

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('student_token')
  if (to.meta.requiresAuth) {
    if (!token || isTokenExpired(token)) {
      localStorage.removeItem('student_token')
      localStorage.removeItem('student_id')
      next('/login')
      return
    }
  }
  next()
})
```

2. 页面 Title 动态设置：
```javascript
router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - AI智慧阅读` : 'AI智慧阅读'
})
```

两端都需要加。

---

### P1-15：isTeacherGroup 逻辑修复（#52）

- 负责人：**Pixel**
- 预估工作量：**0.5 小时**
- 涉及文件：`frontend/student/src/store/student.js`

**具体方案：**

当前逻辑 `isTeacherGroup = !className.value` 不可靠。应该：

方案 A（推荐）：后端在学生登录时返回一个 `is_teacher_group: bool` 字段，前端直接使用。

方案 B（快速修复）：前端改为检查多个条件：
```javascript
// 教师组学生：有特定标识，而非仅仅班级为空
const isTeacherGroup = computed(() => {
  return grade.value === '' && className.value === '' && name.value !== ''
})
```

但最根本的方案是：讨论创建权限应该由后端控制，前端只是隐藏按钮。后端 `create_discussion` 已经有 `get_current_user` 鉴权（需要管理端 token），学生端即使显示了按钮也无法成功创建。所以可以直接移除学生端的创建按钮，改为只有管理端可以创建讨论。

---

### P1-16：无障碍访问基础改造（#65）

- 负责人：**Pixel**
- 预估工作量：**1 天**
- 涉及文件：多个 Vue 组件

**具体方案（优先处理核心交互元素）：**

1. Agent 卡片加键盘支持：
```vue
<div class="agent-card" @click="goChat(agent)" @keydown.enter="goChat(agent)" tabindex="0" role="button" :aria-label="`选择${agent.name}：${agent.desc}`">
```

2. 对话消息加语义标记：
```vue
<div class="messages-area" role="log" aria-label="对话消息" aria-live="polite">
  <div v-for="msg in messages" :key="i" :class="['msg', msg.role]" role="article" :aria-label="msg.role === 'user' ? '我的消息' : 'AI回复'">
```

3. 表单错误提示加 aria-live：Element Plus 的 `el-form-item` 已内置部分 a11y 支持，但自定义错误需要手动添加。

4. SVG 图标加 title：
```html
<svg aria-hidden="true" ...>  <!-- 装饰性图标 -->
<svg role="img" aria-label="书本图标" ...>  <!-- 有含义的图标 -->
```

---
## P2 — 体验优化（锦上添花）

### P2-01：管理端 401 跳转优化（#55）

- 负责人：**Pixel**
- 预估工作量：**0.5 小时**
- 涉及文件：`frontend/admin/src/utils/request.js`

**方案：** 将 `window.location.href = '/login'` 改为通过导入 router 实例调用 `router.push('/login')`，避免硬刷新丢失状态。需要将 router 实例从 `router/index.js` 导出。

---

### P2-02：resetChat 后 URL 恢复（#54）

- 负责人：**Pixel**
- 预估工作量：**0.5 小时**
- 涉及文件：`frontend/student/src/views/chat/Index.vue`

**方案：** `resetChat` 函数末尾添加：
```javascript
router.replace(`/chat/${agentId}`)
```

---

### P2-03：讨论卡片响应式断点（#63）

- 负责人：**Pixel**
- 预估工作量：**0.5 小时**
- 涉及文件：`frontend/student/src/views/discussion/Index.vue`

**方案：** 将 `<el-col :span="8" :xs="24" :sm="12">` 改为 `<el-col :span="8" :xs="24" :sm="12" :md="12" :lg="8">`，中等屏幕显示两列。

---

### P2-04：学生端 Loading 骨架屏（#64）

- 负责人：**Pixel**
- 预估工作量：**1 天**
- 涉及文件：`student/src/views/Home.vue`、`student/src/views/chat/History.vue`

**方案：** 使用 Element Plus 的 `<el-skeleton>` 组件替换"加载中..."文字：
```vue
<el-skeleton v-if="loading" :rows="5" animated />
```
首页排行榜、对话历史列表、讨论列表都需要加。

---

### P2-05：SVG 图标无障碍 + 颜色对比度（#66 #67）

- 负责人：**Pixel**
- 预估工作量：**1 天**
- 涉及文件：多个组件

**方案：**
1. 装饰性 SVG 加 `aria-hidden="true"`
2. 有含义的 SVG 加 `role="img"` + `aria-label`
3. 将 `#ccc` 文字色提升到 `#888`（对比度 ≥ 4.5:1），`#999` 提升到 `#767676`

---

### P2-06：键盘导航 + 表单 aria-live（#68 #69）

- 负责人：**Pixel**
- 预估工作量：**0.5 天**
- 涉及文件：`Home.vue`、`Login.vue`、`chat/Index.vue`

**方案：** 所有可点击的 `div` 加 `tabindex="0"` + `@keydown.enter` 事件。表单区域加 `aria-live="polite"` 容器包裹错误提示。

---

### P2-07：接口风格统一（#43）

- 负责人：**Forge**
- 预估工作量：**0.5 天**
- 涉及文件：`backend/app/api/reading.py`

**方案：** 将 `search_class_reports` 改为 POST + request body 风格，与其他搜索接口保持一致。前端管理端 `api/index.js` 的 `searchReports` 调用方式同步修改。

---

### P2-08：文件列表用户隔离（#48）

- 负责人：**Forge**
- 预估工作量：**0.5 天**
- 涉及文件：`backend/app/api/files.py`、`backend/app/models/` 新增文件记录表

**方案：** 新建 `FileRecord` 模型记录上传者信息，`list_files` 按当前用户过滤。或者简单方案：按用户 ID 创建子目录隔离。

---

### P2-09：家长专属视图（用户旅程补充）

- 负责人：**协作**
- 预估工作量：**3-5 天**（可作为后续版本规划）
- 涉及文件：新建家长端或在管理端加家长视图

**方案：** 当前 `role=3` 的家长登录管理端后看到的和教师一样。建议：
1. 短期：管理端根据 `role=3` 隐藏不相关菜单（用户管理、班级讨论管理），只显示"我的孩子"相关数据
2. 长期：新建家长端，展示孩子的阅读进度、AI 对话摘要、成长轨迹

---

### P2-10：数据闭环增强 — 阅读行为埋点

- 负责人：**协作**
- 预估工作量：**2-3 天**（可作为后续版本规划）
- 涉及文件：新建 `backend/app/models/activity_log.py`、前端多处

**方案：**
1. 新建 `ActivityLog` 模型记录学生行为（登录、开始对话、发送消息、参与讨论等）
2. 前端在关键节点调用埋点接口
3. Dashboard 展示活跃度趋势、学生参与度分布

---

## 任务总览

| 优先级 | 任务数 | 预估总工作量 | Forge | Pixel | 协作 |
|--------|--------|-------------|-------|-------|------|
| **P0** | 4 个 | **2 天** | 1 天 | 0.5 天 | 0.5 天 |
| **P1** | 16 个 | **12 天** | 4.5 天 | 5.5 天 | 2 天 |
| **P2** | 10 个 | **10-13 天** | 1 天 | 4 天 | 5-8 天 |
| **合计** | **30 个任务** | **24-27 天** | | | |

## 推荐执行顺序

### 第一周：P0 全部 + P1 安全相关
1. P0-01 讨论接口鉴权（Forge，0.5天）
2. P0-02 学生端 401 处理（Pixel，0.5天）
3. P0-03 删除权限校验（Forge，0.5天）
4. P0-04 SECRET_KEY 固化（Forge，0.5小时）
5. P1-01 全局异常处理+限流（Forge，1天）
6. P1-05 排行榜安全加固（Forge，0.5小时）
7. P1-06 前后端参数对齐（协作，0.5天）
8. P1-07 私有讨论信息保护（协作，0.5天）
9. P1-14 路由守卫+页面Title（Pixel，0.5天）
10. P1-15 isTeacherGroup 修复（Pixel，0.5小时）

### 第二周：P1 性能 + 体验
11. P1-02 N+1 查询优化（Forge，0.5天）
12. P1-03 数据库索引（Forge，0.5小时）
13. P1-04 批量导入增强（Forge，1天）
14. P1-08 Dashboard 数据可视化（Pixel，2天）
15. P1-09 聊天详情 Markdown（Pixel，0.5天）
16. P1-10 班级筛选动态化（协作，1天）

### 第三周：P1 功能补全 + P2 开始
17. P1-11 报告查看全文（Pixel，0.5天）
18. P1-12 讨论消息删除（协作，1天）
19. P1-13 数据导出功能（协作，2天）
20. P1-16 无障碍基础改造（Pixel，1天）
21. P2-01 ~ P2-06 前端细节优化（Pixel，3天）

### 第四周及以后：P2 剩余
22. P2-07 ~ P2-08 后端优化（Forge，1天）
23. P2-09 家长视图（协作，3-5天）
24. P2-10 数据闭环埋点（协作，2-3天）

---

> 备注：以上工作量为预估值，实际开发中可能因技术难点或需求变更有所调整。P0 任务必须在第一周内全部完成，P1 任务建议在两周内完成。P2 任务可根据排期灵活安排。
