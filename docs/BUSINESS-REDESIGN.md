# 📚 AI阅读平台业务重设计方案

## 🎯 核心定位

**AI辅助的中小学阅读管理平台**
- 学生通过AI对话深度理解书籍
- 自动生成阅读报告
- 老师批阅和管理
- 班级讨论和互动

---

## 📊 完整业务流程

### 学生视角

```
1. 选择阅读伙伴（5个AI智能体）
   ↓
2. 开始阅读对话
   - 与AI讨论书籍内容
   - AI引导深度思考
   - 系统自动记录对话
   ↓
3. 生成阅读报告
   - AI根据对话自动生成报告草稿
   - 学生编辑完善
   - 提交给老师
   ↓
4. 查看批阅结果
   - 老师评分和评语
   - 查看排行榜
   ↓
5. 参与班级讨论（可选）
   - 分享读后感
   - 辩论观点
   - 故事接龙
```

### 教师视角

```
1. 发布阅读任务（可选）
   - 指定书籍
   - 设置要求
   - 设置截止日期
   ↓
2. 查看学生提交
   - 阅读报告列表
   - 查看对话记录
   - 筛选未批阅
   ↓
3. 批阅报告
   - 打分（0-100）
   - 写评语
   - 标记已读
   ↓
4. 创建班级讨论
   - 普通讨论
   - 辩论模式
   - 故事接龙
   ↓
5. 数据分析
   - 班级阅读统计
   - 学生排行榜
   - 智能体使用情况
```

---

## 🗂️ 数据模型优化

### 1. 新增：阅读任务表（ReadingTask）

```python
class ReadingTask(Base):
    """阅读任务表（老师发布的阅读任务）"""
    __tablename__ = "reading_task"
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False, comment="任务标题")
    book_name = Column(String(200), nullable=False, comment="书籍名称")
    description = Column(Text, default="", comment="任务描述/要求")
    creator_id = Column(Integer, ForeignKey("sys_user.id"), nullable=False)
    grade = Column(String(20), default="", comment="年级")
    class_name = Column(String(50), default="", comment="班级")
    deadline = Column(DateTime, nullable=True, comment="截止日期")
    min_words = Column(Integer, default=0, comment="最少字数要求")
    status = Column(Integer, default=1, comment="状态: 0草稿 1进行中 2已结束")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
```

### 2. 优化：阅读记录表（ReadingRecord）

```python
class ReadingRecord(Base):
    """阅读记录表（学生提交的阅读报告）"""
    __tablename__ = "reading_record"
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("student.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("reading_task.id"), nullable=True, comment="关联任务ID（可选）")
    book_name = Column(String(200), nullable=False, comment="书籍名称")
    report = Column(Text, default="", comment="阅读报告内容")
    chat_id = Column(String(100), default="", comment="关联AI对话ID")
    app_id = Column(String(100), default="", comment="使用的智能体ID")
    word_count = Column(Integer, default=0, comment="报告字数")
    
    # 批阅相关
    score = Column(Float, default=0, comment="评分0-100")
    comment = Column(Text, default="", comment="老师评语")
    is_reviewed = Column(Boolean, default=False, comment="是否已批阅")
    reviewer_id = Column(Integer, ForeignKey("sys_user.id"), nullable=True, comment="批阅人ID")
    reviewed_at = Column(DateTime, nullable=True, comment="批阅时间")
    
    # 状态
    status = Column(Integer, default=0, comment="状态: 0草稿 1已提交 2已批阅")
    submitted_at = Column(DateTime, nullable=True, comment="提交时间")
    reading_time = Column(DateTime, nullable=True, comment="阅读时间")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
```

### 3. 保持：班级讨论表（ClassDiscussion）

保持现有设计，已经很清晰了。

---

## 🎨 页面功能设计

### 学生端页面

#### 1. 首页（Home）
```
┌─────────────────────────────────────┐
│ 📚 选择你的阅读伙伴                    │
│ ┌──────┐ ┌──────┐ ┌──────┐          │
│ │好书童│ │好角色│ │好故事│ ...      │
│ └──────┘ └──────┘ └──────┘          │
├─────────────────────────────────────┤
│ 📋 我的阅读任务（新增）                │
│ • 《西游记》读后感 - 截止3月10日       │
│ • 《三国演义》人物分析 - 进行中        │
├─────────────────────────────────────┤
│ 🏆 排行榜                            │
│ • 阅读认证排行                        │
│ • 使用量排行                          │
└─────────────────────────────────────┘
```

#### 2. AI对话页（Chat）
```
┌─────────────────────────────────────┐
│ 🤖 好书童                            │
│ 正在讨论：《西游记》                  │
├─────────────────────────────────────┤
│ [对话区域]                           │
│                                     │
│ AI: 你觉得孙悟空最大的特点是什么？    │
│ 我: 我觉得是勇敢和机智...            │
│                                     │
├─────────────────────────────────────┤
│ [输入框]                             │
│ ┌─────────────────────────────────┐ │
│ │ 输入消息...          [生成报告] │ │ ← 新增按钮
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

#### 3. 我的报告（新增页面）
```
┌─────────────────────────────────────┐
│ 📝 我的阅读报告                       │
├─────────────────────────────────────┤
│ 筛选: [全部] [草稿] [已提交] [已批阅] │
├─────────────────────────────────────┤
│ ┌─────────────────────────────────┐ │
│ │ 《西游记》读后感                  │ │
│ │ 状态: 已批阅 | 得分: 85分         │ │
│ │ 老师评语: 写得很好，继续加油！     │ │
│ │ [查看详情]                        │ │
│ └─────────────────────────────────┘ │
│ ┌─────────────────────────────────┐ │
│ │ 《三国演义》人物分析               │ │
│ │ 状态: 草稿 | 字数: 328字          │ │
│ │ [继续编辑] [提交]                 │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

#### 4. 班级讨论（新增页面）
```
┌─────────────────────────────────────┐
│ 💬 班级讨论                           │
├─────────────────────────────────────┤
│ [置顶] 《西游记》读后感分享            │
│ 三年级5班 | 32条消息                  │
│                                     │
│ 《红楼梦》人物讨论                    │
│ 三年级5班 | 15条消息                  │
│                                     │
│ [辩论] 孙悟空vs猪八戒谁更重要？        │
│ 三年级5班 | 48条消息                  │
└─────────────────────────────────────┘
```

### 管理端页面

#### 1. Dashboard（优化）
```
┌─────────────────────────────────────┐
│ 📊 数据概览                           │
│ ┌────────┐ ┌────────┐ ┌────────┐   │
│ │学生总数│ │阅读总数│ │待批阅  │   │
│ │  156   │ │  423   │ │   12   │   │
│ └────────┘ └────────┘ └────────┘   │
├─────────────────────────────────────┤
│ 📈 近30天阅读趋势                     │
│ [折线图]                             │
├─────────────────────────────────────┤
│ 🤖 智能体使用占比                     │
│ [饼图]                               │
└─────────────────────────────────────┘
```

#### 2. 阅读任务（新增页面）
```
┌─────────────────────────────────────┐
│ 📋 阅读任务管理          [+ 新建任务] │
├─────────────────────────────────────┤
│ ┌─────────────────────────────────┐ │
│ │ 《西游记》读后感                  │ │
│ │ 三年级5班 | 截止: 3月10日         │ │
│ │ 已提交: 28/32 | 已批阅: 15/28    │ │
│ │ [查看提交] [编辑] [结束]          │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

#### 3. 待批阅报告（优化现有"班级报告"）
```
┌─────────────────────────────────────┐
│ ✍️ 待批阅报告                         │
├─────────────────────────────────────┤
│ 筛选: [全部] [未批阅] [已批阅]        │
│ 班级: [三年级5班 ▼]                  │
├─────────────────────────────────────┤
│ ┌─────────────────────────────────┐ │
│ │ 张小明 - 《西游记》读后感          │ │
│ │ 提交时间: 2026-03-01 14:30       │ │
│ │ 字数: 856字 | 对话: 23轮          │ │
│ │ [批阅] [查看对话]                 │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

#### 4. 批阅页面（新增）
```
┌─────────────────────────────────────┐
│ ✍️ 批阅报告                           │
│ 学生: 张小明 | 书籍: 《西游记》        │
├─────────────────────────────────────┤
│ [阅读报告内容]                        │
│ 这本书讲述了唐僧师徒四人西天取经...   │
│                                     │
├─────────────────────────────────────┤
│ [AI对话记录] (可展开查看)             │
│ 共23轮对话，点击查看详情              │
├─────────────────────────────────────┤
│ 评分: [____] 分 (0-100)              │
│ 评语: [___________________]          │
│       [___________________]          │
│                                     │
│ [保存] [提交批阅]                     │
└─────────────────────────────────────┘
```

---

## 🔄 核心业务流程

### 流程1: 自由阅读（无任务）

```
学生 → 选择智能体 → AI对话 → 点击"生成报告" 
→ AI自动生成草稿 → 学生编辑 → 提交 
→ 老师批阅 → 学生查看结果
```

### 流程2: 任务阅读（有任务）

```
老师 → 创建阅读任务 → 学生看到任务 
→ 学生开始阅读 → AI对话 → 生成报告 → 提交（关联任务）
→ 老师批阅 → 学生查看结果
```

### 流程3: 班级讨论

```
老师 → 创建讨论话题 → 学生参与讨论 
→ 发送消息 → 其他学生回复 
→ 老师可查看讨论内容
```

---

## 🛠️ 技术实现要点

### 1. AI自动生成报告

```python
# 新增API: POST /api/chat/generate-report
# 根据chat_id获取对话历史，调用AI生成报告草稿

def generate_report(chat_id: str, student_id: int):
    # 1. 获取对话历史
    messages = get_chat_history(chat_id)
    
    # 2. 构造prompt
    prompt = f"""
    根据以下学生与AI的对话记录，生成一份阅读报告：
    
    对话记录：
    {messages}
    
    请生成一份结构清晰的阅读报告，包括：
    1. 书籍概述
    2. 主要内容
    3. 个人感悟
    4. 总结
    """
    
    # 3. 调用AI生成
    report = call_ai_api(prompt)
    
    # 4. 创建草稿
    record = ReadingRecord(
        student_id=student_id,
        chat_id=chat_id,
        report=report,
        status=0,  # 草稿
        word_count=len(report)
    )
    db.add(record)
    
    return report
```

### 2. 报告提交流程

```python
# 学生端: 编辑报告 → 点击提交
# API: PUT /api/reading-records/{id}/submit

def submit_report(record_id: int):
    record = db.query(ReadingRecord).get(record_id)
    record.status = 1  # 已提交
    record.submitted_at = datetime.now()
    db.commit()
```

### 3. 老师批阅流程

```python
# 管理端: 批阅页面 → 打分+评语 → 提交批阅
# API: PUT /api/reading-records/{id}/review

def review_report(record_id: int, score: float, comment: str, reviewer_id: int):
    record = db.query(ReadingRecord).get(record_id)
    record.score = score
    record.comment = comment
    record.is_reviewed = True
    record.reviewer_id = reviewer_id
    record.reviewed_at = datetime.now()
    record.status = 2  # 已批阅
    db.commit()
```

---

## 📝 数据库迁移计划

### 第一步：新增字段（不影响现有功能）

```sql
-- 阅读记录表新增字段
ALTER TABLE reading_record ADD COLUMN task_id INTEGER;
ALTER TABLE reading_record ADD COLUMN app_id VARCHAR(100) DEFAULT '';
ALTER TABLE reading_record ADD COLUMN word_count INTEGER DEFAULT 0;
ALTER TABLE reading_record ADD COLUMN comment TEXT DEFAULT '';
ALTER TABLE reading_record ADD COLUMN is_reviewed BOOLEAN DEFAULT FALSE;
ALTER TABLE reading_record ADD COLUMN reviewer_id INTEGER;
ALTER TABLE reading_record ADD COLUMN reviewed_at DATETIME;
ALTER TABLE reading_record ADD COLUMN status INTEGER DEFAULT 1;
ALTER TABLE reading_record ADD COLUMN submitted_at DATETIME;

-- 重命名字段（保持兼容）
-- is_read → is_reviewed (批阅状态更准确)
-- reader → reviewer_id (改为外键)
```

### 第二步：创建新表

```sql
-- 阅读任务表
CREATE TABLE reading_task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title VARCHAR(200) NOT NULL,
    book_name VARCHAR(200) NOT NULL,
    description TEXT DEFAULT '',
    creator_id INTEGER NOT NULL,
    grade VARCHAR(20) DEFAULT '',
    class_name VARCHAR(50) DEFAULT '',
    deadline DATETIME,
    min_words INTEGER DEFAULT 0,
    status INTEGER DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (creator_id) REFERENCES sys_user(id)
);
```

### 第三步：数据迁移

```python
# 将现有数据的status设置为1（已提交）
# 将is_read=True的记录设置为status=2（已批阅）
UPDATE reading_record SET status = 2 WHERE is_read = TRUE;
UPDATE reading_record SET status = 1 WHERE is_read = FALSE;
```

---

## 🎯 实施计划

### Phase 1: 核心流程（1-2天）
- [ ] 数据库迁移（新增字段和表）
- [ ] 后端API：生成报告、提交报告、批阅报告
- [ ] 学生端：生成报告按钮、我的报告页面
- [ ] 管理端：批阅页面优化

### Phase 2: 任务系统（1天）
- [ ] 后端API：任务CRUD
- [ ] 管理端：任务管理页面
- [ ] 学生端：任务列表展示

### Phase 3: 讨论优化（0.5天）
- [ ] 学生端：班级讨论页面
- [ ] 讨论与书籍关联

### Phase 4: 测试和优化（0.5天）
- [ ] 完整流程测试
- [ ] 修复bug
- [ ] 性能优化

**总计：3-4天完成**

---

## ✅ 优势

1. **业务流程清晰** - 学生知道怎么用，老师知道怎么管
2. **最小改动** - 基于现有代码，不推倒重来
3. **向后兼容** - 现有数据不丢失
4. **可扩展** - 未来可以加测评、作业等功能
5. **用户体验好** - 每个角色都有清晰的操作路径

---

## 🚀 下一步

Sun，这个方案你觉得怎么样？如果认可，我可以：

1. 立即开始实施Phase 1
2. 或者你有其他想法，我们再调整

需要我开始动手吗？
