# PRD - AI阅读管理平台功能补充

**文档版本**: v1.0  
**创建日期**: 2026-03-03  
**产品经理**: Luna 🌙  
**项目路径**: /Users/rbl/ai-reading

---

## 📋 目录

1. [需求背景](#需求背景)
2. [目标用户](#目标用户)
3. [功能概览](#功能概览)
4. [管理后台功能补充](#管理后台功能补充)
5. [教师端功能补充](#教师端功能补充)
6. [学生端功能补充](#学生端功能补充)
7. [数据结构设计](#数据结构设计)
8. [优先级排序](#优先级排序)
9. [验收标准](#验收标准)

---

## 需求背景

### 现状分析
当前 AI 阅读管理平台已完成基础业务流程（AI对话 → 生成报告 → 提交 → 批阅），但管理后台功能单薄，仅支持用户管理，缺少对核心业务数据的管理和统计能力。

### 问题描述
- **管理后台**: 无法管理文章、题目、答题记录、班级等核心数据，缺少数据统计和系统配置功能
- **教师端**: 无法查看学生详细学习情况，缺少作业布置和数据导出功能
- **学生端**: 基础功能完善，但缺少错题本、排行榜等激励机制

### 业务目标
1. 完善管理后台的数据管理能力，支持全平台数据监控
2. 增强教师端的教学管理功能，提升教学效率
3. 优化学生端体验，增加学习激励机制

---

## 目标用户

### 超级管理员 / 管理员（role=0/1）
- **需求**: 全平台数据管理、质量审核、系统配置、数据统计
- **使用场景**: 平台运营、内容审核、成本监控

### 教师（role=2）
- **需求**: 学生学习情况跟踪、作业布置、数据导出、班级管理
- **使用场景**: 日常教学、作业管理、学情分析

### 学生
- **需求**: 学习记录查看、错题复习、排行榜激励
- **使用场景**: 日常学习、自我提升

---

## 功能概览

### 管理后台新增功能
1. 文章管理（审核、删除、统计）
2. 题目管理（题库、质量审核）
3. 答题记录管理（全平台数据）
4. 班级管理
5. 数据统计（日活、答题率、AI成本）
6. 系统配置

### 教师端新增功能
1. 学生学习情况详细页
2. 作业布置功能
3. 数据导出

### 学生端新增功能
1. 错题本
2. 排行榜

---

## 管理后台功能补充

### 1. 文章管理

#### 1.1 功能描述
管理平台内所有阅读文章/书籍，支持审核、删除、统计等操作。

#### 1.2 用户故事
- **US-001**: As a 管理员, I want to 查看所有文章列表, So that 我可以了解平台内容情况
- **US-002**: As a 管理员, I want to 审核待发布文章, So that 确保内容质量
- **US-003**: As a 管理员, I want to 删除不合规文章, So that 维护平台内容健康
- **US-004**: As a 管理员, I want to 查看文章统计数据, So that 了解内容使用情况

#### 1.3 页面结构

**文章列表页 (`/admin/articles`)**

字段说明：
- 文章ID（自增主键）
- 文章标题（必填，最长200字符）
- 作者（选填，最长50字符）
- 分类（选填：小说/散文/诗歌/科普/其他）
- 字数（自动统计）
- 状态（0=草稿, 1=待审核, 2=已发布, 3=已下架）
- 阅读次数（统计）
- 创建时间
- 更新时间

筛选条件：
- 按标题搜索（模糊匹配）
- 按分类筛选（下拉选择）
- 按状态筛选（下拉选择）
- 按创建时间范围筛选（日期选择器）

操作按钮：
- 查看详情
- 编辑
- 审核通过/驳回（仅待审核状态）
- 下架（仅已发布状态）
- 删除（需二次确认）

**文章详情页 (`/admin/articles/:id`)**

显示内容：
- 文章基本信息（标题、作者、分类、字数）
- 文章正文（Markdown渲染）
- 审核记录（审核人、审核时间、审核意见）
- 使用统计（阅读次数、生成报告数、平均评分）
- 关联数据（哪些班级/学生使用过）

操作按钮：
- 编辑文章
- 审核操作（通过/驳回 + 审核意见）
- 下架/上架
- 删除

**文章统计页 (`/admin/articles/statistics`)**

统计维度：
- 文章总数（按状态分类）
- 热门文章 TOP 10（按阅读次数）
- 分类分布（饼图）
- 新增文章趋势（折线图，按周/月）
- 平均阅读完成率

#### 1.4 交互流程

**正常流程 - 审核文章**
1. 管理员进入文章列表页
2. 筛选"待审核"状态
3. 点击某篇文章的"查看详情"
4. 阅读文章内容
5. 点击"审核通过"或"审核驳回"
6. 填写审核意见（驳回时必填）
7. 确认提交
8. 系统更新文章状态，记录审核日志
9. 返回列表页，显示成功提示

**异常流程**
- 文章不存在 → 提示"文章已被删除"，返回列表页
- 文章已被其他管理员审核 → 提示"文章状态已变更"，刷新页面
- 审核意见为空（驳回时）→ 提示"请填写驳回原因"

#### 1.5 验收标准（AC）
- AC-001: 文章列表支持分页，每页20条
- AC-002: 筛选条件可组合使用，实时生效
- AC-003: 审核通过后，文章状态变为"已发布"
- AC-004: 审核驳回后，文章状态变为"草稿"，创建者可修改
- AC-005: 删除文章需二次确认，删除后不可恢复
- AC-006: 文章统计数据每小时更新一次

---

### 2. 题目管理

#### 2.1 功能描述
管理平台题库，支持题目的增删改查、质量审核、分类管理。

#### 2.2 用户故事
- **US-005**: As a 管理员, I want to 创建题目, So that 丰富题库内容
- **US-006**: As a 管理员, I want to 审核教师提交的题目, So that 确保题目质量
- **US-007**: As a 管理员, I want to 按分类管理题目, So that 方便查找和使用
- **US-008**: As a 管理员, I want to 查看题目使用统计, So that 了解题目质量

#### 2.3 数据结构

**题目表 (question)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| title | VARCHAR(500) | 题目标题 | 必填 |
| content | TEXT | 题目内容 | 必填 |
| type | INT | 题目类型 | 0=单选, 1=多选, 2=判断, 3=填空, 4=简答 |
| options | JSON | 选项（单选/多选/判断） | 选填 |
| answer | TEXT | 参考答案 | 必填 |
| analysis | TEXT | 答案解析 | 选填 |
| difficulty | INT | 难度 | 1=简单, 2=中等, 3=困难 |
| category | VARCHAR(50) | 分类 | 如"阅读理解"、"文学常识" |
| book_name | VARCHAR(200) | 关联书籍 | 选填 |
| creator_id | INT | 创建人ID | 外键 sys_user.id |
| status | INT | 状态 | 0=草稿, 1=待审核, 2=已发布, 3=已下架 |
| audit_user_id | INT | 审核人ID | 外键 sys_user.id |
| audit_time | DATETIME | 审核时间 | 选填 |
| audit_comment | TEXT | 审核意见 | 选填 |
| use_count | INT | 使用次数 | 默认0 |
| correct_rate | FLOAT | 正确率 | 0-1，默认0 |
| created_at | DATETIME | 创建时间 | 自动 |
| updated_at | DATETIME | 更新时间 | 自动 |

**索引设计**
- idx_status: (status)
- idx_category: (category)
- idx_difficulty: (difficulty)
- idx_creator: (creator_id)
- idx_book: (book_name)

#### 2.4 页面结构

**题目列表页 (`/admin/questions`)**

筛选条件：
- 按题目标题搜索
- 按题目类型筛选
- 按难度筛选
- 按分类筛选
- 按状态筛选
- 按关联书籍筛选

列表字段：
- 题目ID
- 题目标题（截取前50字）
- 类型标签
- 难度标签
- 分类
- 状态
- 使用次数
- 正确率
- 创建人
- 创建时间
- 操作按钮

操作按钮：
- 查看详情
- 编辑
- 审核（仅待审核状态）
- 下架/上架
- 删除

**题目详情页 (`/admin/questions/:id`)**

显示内容：
- 题目基本信息
- 题目内容（Markdown渲染）
- 选项（如有）
- 参考答案
- 答案解析
- 审核记录
- 使用统计（使用次数、正确率、错误分布）

**题目创建/编辑页 (`/admin/questions/create` 或 `/admin/questions/:id/edit`)**

表单字段：
- 题目标题（必填，最长500字符）
- 题目内容（必填，富文本编辑器）
- 题目类型（必选，单选框）
- 选项设置（根据类型动态显示）
  - 单选：A/B/C/D 四个选项，可增减
  - 多选：A/B/C/D 四个选项，可增减
  - 判断：正确/错误
  - 填空：无需选项
  - 简答：无需选项
- 参考答案（必填）
- 答案解析（选填，富文本编辑器）
- 难度（必选，单选框）
- 分类（必选，下拉选择或输入）
- 关联书籍（选填，自动补全）

校验规则：
- 题目标题不能为空
- 题目内容不能为空
- 单选/多选至少有2个选项
- 参考答案不能为空
- 分类不能为空

**题目统计页 (`/admin/questions/statistics`)**

统计维度：
- 题目总数（按状态/类型/难度分类）
- 题目使用排行 TOP 20
- 正确率最低的题目 TOP 10（需优化）
- 分类分布（饼图）
- 难度分布（柱状图）
- 新增题目趋势（折线图）

#### 2.5 交互流程

**正常流程 - 创建题目**
1. 管理员点击"创建题目"按钮
2. 填写题目标题
3. 选择题目类型
4. 根据类型填写选项（如需要）
5. 填写参考答案
6. 填写答案解析（可选）
7. 选择难度和分类
8. 关联书籍（可选）
9. 点击"保存草稿"或"提交审核"
10. 系统校验数据
11. 保存成功，返回列表页

**正常流程 - 审核题目**
1. 管理员进入题目列表页
2. 筛选"待审核"状态
3. 点击某题目的"审核"按钮
4. 查看题目详情
5. 选择"审核通过"或"审核驳回"
6. 填写审核意见（驳回时必填）
7. 确认提交
8. 系统更新题目状态，记录审核日志
9. 返回列表页

**异常流程**
- 题目标题为空 → 提示"请填写题目标题"
- 选项少于2个（单选/多选）→ 提示"至少需要2个选项"
- 参考答案为空 → 提示"请填写参考答案"
- 题目已被删除 → 提示"题目不存在"，返回列表页

#### 2.6 验收标准（AC）
- AC-007: 支持5种题目类型（单选/多选/判断/填空/简答）
- AC-008: 单选/多选题至少有2个选项，最多10个选项
- AC-009: 题目内容支持Markdown格式
- AC-010: 审核通过后，题目状态变为"已发布"
- AC-011: 题目使用次数和正确率实时更新
- AC-012: 删除题目需二次确认，已被使用的题目不可删除（只能下架）

---

### 3. 答题记录管理

#### 3.1 功能描述
查看和管理全平台的答题记录，支持按学生、题目、时间等维度筛选和统计。

#### 3.2 用户故事
- **US-009**: As a 管理员, I want to 查看所有答题记录, So that 了解平台使用情况
- **US-010**: As a 管理员, I want to 按学生查看答题记录, So that 分析学生学习情况
- **US-011**: As a 管理员, I want to 按题目查看答题记录, So that 分析题目质量
- **US-012**: As a 管理员, I want to 导出答题记录, So that 进行数据分析

#### 3.3 数据结构

**答题记录表 (answer_record)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| student_id | INT | 学生ID | 外键 student.id |
| question_id | INT | 题目ID | 外键 question.id |
| task_id | INT | 任务ID | 外键 reading_task.id，可为空 |
| student_answer | TEXT | 学生答案 | 必填 |
| is_correct | BOOLEAN | 是否正确 | 默认false |
| score | FLOAT | 得分 | 0-100 |
| time_spent | INT | 答题用时（秒） | 默认0 |
| answer_time | DATETIME | 答题时间 | 自动 |
| created_at | DATETIME | 创建时间 | 自动 |

**索引设计**
- idx_student: (student_id)
- idx_question: (question_id)
- idx_task: (task_id)
- idx_answer_time: (answer_time)
- idx_is_correct: (is_correct)

#### 3.4 页面结构

**答题记录列表页 (`/admin/answer-records`)**

筛选条件：
- 按学生姓名/学号搜索
- 按题目标题搜索
- 按班级筛选
- 按正确/错误筛选
- 按答题时间范围筛选
- 按任务筛选

列表字段：
- 记录ID
- 学生姓名
- 学号
- 班级
- 题目标题（截取）
- 学生答案（截取）
- 是否正确（标签）
- 得分
- 答题用时
- 答题时间
- 操作按钮

操作按钮：
- 查看详情
- 删除（需二次确认）

**答题记录详情页 (`/admin/answer-records/:id`)**

显示内容：
- 学生信息（姓名、学号、班级）
- 题目信息（标题、内容、类型、难度）
- 学生答案
- 参考答案
- 答案解析
- 是否正确
- 得分
- 答题用时
- 答题时间

**答题统计页 (`/admin/answer-records/statistics`)**

统计维度：
- 总答题次数
- 平均正确率
- 平均答题用时
- 按班级统计（正确率、答题量）
- 按题目类型统计（正确率）
- 按难度统计（正确率）
- 答题趋势（折线图，按天/周/月）
- 高频错题 TOP 20

导出功能：
- 导出当前筛选结果为 Excel
- 字段：学生姓名、学号、班级、题目标题、学生答案、参考答案、是否正确、得分、答题用时、答题时间

#### 3.5 交互流程

**正常流程 - 查看答题记录**
1. 管理员进入答题记录列表页
2. 设置筛选条件（如按班级、时间范围）
3. 点击"查询"按钮
4. 系统返回符合条件的记录列表
5. 点击某条记录的"查看详情"
6. 查看详细答题信息

**正常流程 - 导出答题记录**
1. 管理员设置筛选条件
2. 点击"导出"按钮
3. 系统生成 Excel 文件
4. 浏览器自动下载文件

**异常流程**
- 筛选条件无结果 → 提示"暂无数据"
- 导出数据量过大（>10000条）→ 提示"数据量过大，请缩小筛选范围"
- 记录已被删除 → 提示"记录不存在"

#### 3.6 验收标准（AC）
- AC-013: 答题记录列表支持分页，每页50条
- AC-014: 筛选条件可组合使用，实时生效
- AC-015: 导出功能支持当前筛选结果，最多10000条
- AC-016: 答题统计数据每小时更新一次
- AC-017: 删除答题记录需二次确认，删除后不可恢复

---

### 4. 班级管理

#### 4.1 功能描述
统一管理平台内所有班级信息，支持班级的增删改查、学生分配、教师分配。

#### 4.2 用户故事
- **US-013**: As a 管理员, I want to 创建班级, So that 组织学生和教师
- **US-014**: As a 管理员, I want to 为班级分配教师, So that 明确教学责任
- **US-015**: As a 管理员, I want to 批量导入学生到班级, So that 提高效率
- **US-016**: As a 管理员, I want to 查看班级统计数据, So that 了解班级情况

#### 4.3 数据结构

**班级表 (class)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| grade | VARCHAR(20) | 年级 | 必填，如"三年级" |
| class_num | VARCHAR(20) | 班级号 | 必填，如"5班" |
| class_name | VARCHAR(50) | 完整班级名 | 必填，如"三年级5班" |
| head_teacher_id | INT | 班主任ID | 外键 sys_user.id，可为空 |
| student_count | INT | 学生人数 | 默认0，自动统计 |
| description | TEXT | 班级描述 | 选填 |
| status | INT | 状态 | 0=停用, 1=启用 |
| created_at | DATETIME | 创建时间 | 自动 |
| updated_at | DATETIME | 更新时间 | 自动 |

**索引设计**
- idx_grade: (grade)
- idx_class_name: (class_name)
- idx_head_teacher: (head_teacher_id)
- unique_grade_class: (grade, class_num) 唯一索引

**班级教师关联表 (class_teacher)** - 复用现有 teacher_class 表

#### 4.4 页面结构

**班级列表页 (`/admin/classes`)**

筛选条件：
- 按年级筛选
- 按班级名搜索
- 按状态筛选

列表字段：
- 班级ID
- 年级
- 班级号
- 完整班级名
- 班主任姓名
- 学生人数
- 状态标签
- 创建时间
- 操作按钮

操作按钮：
- 查看详情
- 编辑
- 分配教师
- 停用/启用
- 删除（需二次确认）

**班级详情页 (`/admin/classes/:id`)**

显示内容：
- 班级基本信息
- 班主任信息
- 任课教师列表（姓名、科目）
- 学生列表（姓名、学号、状态）
- 班级统计数据
  - 学生总数
  - 活跃学生数（近7天有登录）
  - 平均阅读报告数
  - 平均答题数
  - 班级平均分

操作按钮：
- 编辑班级信息
- 添加学生
- 批量导入学生
- 移除学生
- 分配教师

**班级创建/编辑页 (`/admin/classes/create` 或 `/admin/classes/:id/edit`)**

表单字段：
- 年级（必选，下拉选择：一年级~九年级）
- 班级号（必填，如"5班"）
- 完整班级名（自动生成，可手动修改）
- 班主任（选填，下拉选择教师列表）
- 班级描述（选填，最长500字符）
- 状态（必选，单选框：启用/停用）

校验规则：
- 年级不能为空
- 班级号不能为空
- 同一年级下班级号不能重复
- 班主任必须是教师角色（role=2）

**教师分配页 (`/admin/classes/:id/teachers`)**

显示内容：
- 当前班级信息
- 已分配教师列表（姓名、科目、是否班主任）
- 可分配教师列表（姓名、已带班级数）

操作：
- 添加教师（从可分配列表选择）
- 设置为班主任
- 移除教师

#### 4.5 交互流程

**正常流程 - 创建班级**
1. 管理员点击"创建班级"按钮
2. 选择年级
3. 填写班级号
4. 系统自动生成完整班级名（可修改）
5. 选择班主任（可选）
6. 填写班级描述（可选）
7. 点击"保存"按钮
8. 系统校验数据（年级+班级号唯一性）
9. 保存成功，返回列表页

**正常流程 - 分配教师**
1. 管理员进入班级详情页
2. 点击"分配教师"按钮
3. 从可分配教师列表中选择教师
4. 选择是否设为班主任
5. 点击"确认"按钮
6. 系统创建班级-教师关联记录
7. 更新班级信息，刷新页面

**正常流程 - 批量导入学生**
1. 管理员进入班级详情页
2. 点击"批量导入学生"按钮
3. 下载 Excel 模板
4. 填写学生信息（学号、姓名）
5. 上传 Excel 文件
6. 系统校验数据（学号唯一性、必填字段）
7. 显示导入预览（成功/失败条数）
8. 确认导入
9. 系统批量创建学生记录，关联到班级
10. 显示导入结果

**异常流程**
- 年级+班级号重复 → 提示"该班级已存在"
- 班主任不是教师角色 → 提示"只能选择教师作为班主任"
- 导入学号重复 → 提示"学号已存在：xxx"
- 班级有学生时删除 → 提示"班级内有学生，无法删除"

#### 4.6 验收标准（AC）
- AC-018: 同一年级下班级号唯一
- AC-019: 班主任必须是教师角色（role=2）
- AC-020: 学生人数自动统计，实时更新
- AC-021: 批量导入支持 Excel 格式，最多1000条
- AC-022: 班级有学生时不可删除，只能停用
- AC-023: 停用班级后，学生无法登录

---

### 5. 数据统计

#### 5.1 功能描述
提供全平台数据统计和可视化，包括日活、答题率、AI成本等关键指标。

#### 5.2 用户故事
- **US-017**: As a 管理员, I want to 查看日活数据, So that 了解平台活跃度
- **US-018**: As a 管理员, I want to 查看答题率, So that 评估学习效果
- **US-019**: As a 管理员, I want to 查看AI成本, So that 控制运营成本
- **US-020**: As a 管理员, I want to 导出统计报表, So that 进行数据分析

#### 5.3 数据结构

**日志表 (activity_log)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| user_type | VARCHAR(20) | 用户类型 | student/teacher/admin |
| user_id | INT | 用户ID | 必填 |
| action | VARCHAR(50) | 行为类型 | login/logout/read/answer/chat |
| detail | JSON | 行为详情 | 选填 |
| ip | VARCHAR(50) | IP地址 | 选填 |
| user_agent | VARCHAR(500) | 浏览器信息 | 选填 |
| created_at | DATETIME | 创建时间 | 自动 |

**AI成本记录表 (ai_cost_log)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| student_id | INT | 学生ID | 外键 student.id |
| chat_id | VARCHAR(100) | 对话ID | 必填 |
| model | VARCHAR(50) | 模型名称 | 如"deepseek-chat" |
| prompt_tokens | INT | 输入token数 | 默认0 |
| completion_tokens | INT | 输出token数 | 默认0 |
| total_tokens | INT | 总token数 | 默认0 |
| cost | DECIMAL(10,6) | 成本（元） | 默认0 |
| created_at | DATETIME | 创建时间 | 自动 |

**索引设计**
- idx_activity_user: (user_type, user_id)
- idx_activity_action: (action)
- idx_activity_created: (created_at)
- idx_ai_cost_student: (student_id)
- idx_ai_cost_created: (created_at)

#### 5.4 页面结构

**数据统计页 (`/admin/statistics`)**

**5.4.1 概览卡片**
- 今日活跃用户数（学生/教师）
- 今日新增用户数
- 今日答题次数
- 今日AI对话次数
- 今日AI成本（元）

**5.4.2 日活统计**
- 时间范围选择（今天/近7天/近30天/自定义）
- 折线图：每日活跃用户数（学生/教师分开显示）
- 表格：每日详细数据（日期、学生活跃数、教师活跃数、总活跃数）

**5.4.3 答题统计**
- 时间范围选择
- 柱状图：每日答题次数
- 饼图：答题正确率分布（0-60分/60-80分/80-100分）
- 表格：每日详细数据（日期、答题次数、平均正确率、平均用时）

**5.4.4 AI成本统计**
- 时间范围选择
- 折线图：每日AI成本（元）
- 柱状图：每日token消耗（输入/输出）
- 表格：每日详细数据（日期、对话次数、总token数、总成本）
- 成本排行：消耗最高的学生 TOP 10

**5.4.5 内容统计**
- 文章总数（按状态分类）
- 题目总数（按类型/难度分类）
- 阅读报告总数（按状态分类）
- 班级讨论总数

**5.4.6 导出功能**
- 导出日活数据（Excel）
- 导出答题数据（Excel）
- 导出AI成本数据（Excel）
- 导出综合报表（PDF）

#### 5.5 交互流程

**正常流程 - 查看日活统计**
1. 管理员进入数据统计页
2. 默认显示近7天数据
3. 选择时间范围（如近30天）
4. 系统查询数据库，生成图表
5. 显示折线图和表格

**正常流程 - 导出统计报表**
1. 管理员选择时间范围
2. 点击"导出"按钮
3. 选择导出格式（Excel/PDF）
4. 系统生成文件
5. 浏览器自动下载

**异常流程**
- 时间范围过大（>365天）→ 提示"时间范围不能超过1年"
- 数据为空 → 显示"暂无数据"
- 导出失败 → 提示"导出失败，请稍后重试"

#### 5.6 验收标准（AC）
- AC-024: 日活数据每小时更新一次
- AC-025: 支持自定义时间范围，最长1年
- AC-026: 图表支持交互（hover显示详细数据）
- AC-027: 导出功能支持Excel和PDF格式
- AC-028: AI成本精确到小数点后6位
- AC-029: 统计数据加载时间不超过3秒

---

### 6. 系统配置

#### 6.1 功能描述
管理平台系统级配置，包括AI模型配置、文件上传限制、邮件通知等。

#### 6.2 用户故事
- **US-021**: As a 超级管理员, I want to 配置AI模型参数, So that 优化AI效果
- **US-022**: As a 超级管理员, I want to 设置文件上传限制, So that 控制存储成本
- **US-023**: As a 超级管理员, I want to 配置邮件通知, So that 及时通知用户
- **US-024**: As a 超级管理员, I want to 查看系统日志, So that 排查问题

#### 6.3 数据结构

**系统配置表 (system_config)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| config_key | VARCHAR(100) | 配置键 | 唯一 |
| config_value | TEXT | 配置值 | 必填 |
| config_type | VARCHAR(20) | 配置类型 | string/int/float/bool/json |
| description | VARCHAR(500) | 配置说明 | 选填 |
| is_public | BOOLEAN | 是否公开 | 默认false |
| updated_by | INT | 更新人ID | 外键 sys_user.id |
| updated_at | DATETIME | 更新时间 | 自动 |

**索引设计**
- unique_config_key: (config_key) 唯一索引

#### 6.4 配置项列表

**AI模型配置**
- `ai.api_key`: API密钥（string，不公开）
- `ai.api_base`: API地址（string）
- `ai.model`: 模型名称（string）
- `ai.temperature`: 温度参数（float，0-2）
- `ai.max_tokens`: 最大token数（int）
- `ai.timeout`: 超时时间（int，秒）

**文件上传配置**
- `upload.max_size`: 最大文件大小（int，MB）
- `upload.allowed_types`: 允许的文件类型（json，数组）
- `upload.storage_path`: 存储路径（string）

**邮件通知配置**
- `email.smtp_host`: SMTP服务器（string）
- `email.smtp_port`: SMTP端口（int）
- `email.smtp_user`: SMTP用户名（string）
- `email.smtp_password`: SMTP密码（string，不公开）
- `email.from_address`: 发件人地址（string）
- `email.from_name`: 发件人名称（string）

**系统配置**
- `system.site_name`: 网站名称（string）
- `system.site_logo`: 网站Logo（string，URL）
- `system.maintenance_mode`: 维护模式（bool）
- `system.register_enabled`: 允许注册（bool）
- `system.login_attempts`: 登录尝试次数（int）
- `system.session_timeout`: 会话超时（int，分钟）

#### 6.5 页面结构

**系统配置页 (`/admin/settings`)**

分组显示：
- AI模型配置
- 文件上传配置
- 邮件通知配置
- 系统配置

每个配置项显示：
- 配置名称
- 配置说明
- 当前值
- 编辑按钮

操作按钮：
- 编辑配置
- 测试连接（AI/邮件）
- 重置为默认值
- 保存全部

**配置编辑弹窗**

表单字段：
- 配置名称（只读）
- 配置说明（只读）
- 配置值（根据类型显示不同输入框）
  - string: 文本框
  - int/float: 数字框
  - bool: 开关
  - json: 代码编辑器

校验规则：
- 必填项不能为空
- 数字类型必须是有效数字
- JSON类型必须是有效JSON格式
- API密钥长度至少32位

**系统日志页 (`/admin/logs`)**

筛选条件：
- 按日志级别筛选（INFO/WARNING/ERROR）
- 按时间范围筛选
- 按关键词搜索

列表字段：
- 日志ID
- 日志级别（标签）
- 日志内容
- 创建时间
- 操作按钮

操作按钮：
- 查看详情
- 清空日志（需二次确认）

#### 6.6 交互流程

**正常流程 - 修改配置**
1. 超级管理员进入系统配置页
2. 找到要修改的配置项
3. 点击"编辑"按钮
4. 修改配置值
5. 点击"保存"按钮
6. 系统校验数据
7. 保存成功，显示提示
8. 刷新页面，显示新值

**正常流程 - 测试AI连接**
1. 超级管理员修改AI配置
2. 点击"测试连接"按钮
3. 系统发送测试请求到AI API
4. 显示测试结果（成功/失败+错误信息）

**异常流程**
- 配置值格式错误 → 提示"配置值格式错误"
- API密钥无效 → 提示"API密钥无效，请检查"
- 邮件配置错误 → 提示"邮件配置错误，无法发送测试邮件"

#### 6.7 验收标准（AC）
- AC-030: 只有超级管理员（role=0）可以访问系统配置
- AC-031: 敏感配置（密钥、密码）不显示明文，显示为 ****
- AC-032: 修改配置后立即生效，无需重启服务
- AC-033: 测试连接功能可验证AI和邮件配置是否正确
- AC-034: 系统日志保留最近30天，自动清理旧日志
- AC-035: 配置修改记录到操作日志，包含修改人和修改时间

---

## 教师端功能补充

### 1. 学生学习情况详细页

#### 1.1 功能描述
为教师提供单个学生的全面学习数据视图，包括阅读记录、答题情况、AI对话记录、学习趋势等。

#### 1.2 用户故事
- **US-025**: As a 教师, I want to 查看学生的阅读记录, So that 了解学生阅读情况
- **US-026**: As a 教师, I want to 查看学生的答题情况, So that 评估学生学习效果
- **US-027**: As a 教师, I want to 查看学生的AI对话记录, So that 了解学生思考过程
- **US-028**: As a 教师, I want to 查看学生的学习趋势, So that 发现学习问题

#### 1.3 页面结构

**学生列表页 (`/teacher/students`)** - 已有，需优化

新增操作按钮：
- 查看学习详情（跳转到详情页）

**学生学习详情页 (`/teacher/students/:id/learning`)**

**1.3.1 学生基本信息卡片**
- 学生姓名
- 学号
- 班级
- 头像（如有）
- 注册时间
- 最后登录时间

**1.3.2 学习概览卡片**
- 累计阅读报告数
- 累计答题数
- 平均答题正确率
- 累计AI对话轮数
- 学习天数（有活动的天数）
- 平均每日学习时长

**1.3.3 阅读记录列表**

筛选条件：
- 按书籍名称搜索
- 按提交时间范围筛选
- 按批阅状态筛选（全部/待批阅/已批阅）

列表字段：
- 书籍名称
- 报告字数
- 提交时间
- 批阅状态
- 得分
- 操作按钮（查看详情/批阅）

分页：每页10条

**1.3.4 答题记录列表**

筛选条件：
- 按题目类型筛选
- 按正确/错误筛选
- 按答题时间范围筛选

列表字段：
- 题目标题（截取前50字）
- 题目类型
- 学生答案（截取）
- 是否正确
- 得分
- 答题用时
- 答题时间
- 操作按钮（查看详情）

分页：每页10条

**1.3.5 AI对话记录列表**

筛选条件：
- 按智能体筛选
- 按对话时间范围筛选

列表字段：
- 对话标题
- 智能体名称
- 对话轮数
- 创建时间
- 操作按钮（查看详情）

分页：每页10条

**1.3.6 学习趋势图表**

- 折线图：近30天每日学习时长
- 柱状图：近30天每日答题数
- 折线图：近30天答题正确率趋势
- 雷达图：能力维度分析（阅读理解/文学常识/写作能力/思维能力）

#### 1.4 交互流程

**正常流程 - 查看学生学习详情**
1. 教师进入学生列表页
2. 点击某学生的"查看学习详情"按钮
3. 系统加载学生学习数据
4. 显示学生学习详情页
5. 教师可切换不同Tab查看详细数据
6. 点击具体记录可查看详情

**正常流程 - 从详情页批阅报告**
1. 教师在学生学习详情页
2. 在阅读记录列表中找到待批阅报告
3. 点击"批阅"按钮
4. 跳转到批阅页面
5. 完成批阅后返回详情页

**异常流程**
- 学生不存在 → 提示"学生不存在"，返回列表页
- 学生不在教师班级 → 提示"无权查看该学生"，返回列表页
- 数据加载失败 → 显示"数据加载失败，请刷新重试"

#### 1.5 验收标准（AC）
- AC-036: 教师只能查看自己班级学生的学习详情
- AC-037: 学习概览数据实时统计
- AC-038: 各列表支持分页和筛选
- AC-039: 学习趋势图表支持交互（hover显示详细数据）
- AC-040: 从详情页可直接跳转到批阅页面

---

### 2. 作业布置功能

#### 2.1 功能描述
教师可以创建阅读作业，指定书籍、题目、截止时间等，学生完成后自动关联到作业。

#### 2.2 用户故事
- **US-029**: As a 教师, I want to 布置阅读作业, So that 学生有明确的学习任务
- **US-030**: As a 教师, I want to 为作业添加题目, So that 检验学生阅读效果
- **US-031**: As a 教师, I want to 查看作业完成情况, So that 跟踪学生进度
- **US-032**: As a 教师, I want to 批量批阅作业, So that 提高批阅效率

#### 2.3 数据结构

**作业表 (homework)** - 复用现有 reading_task 表，新增字段

新增字段：
- `question_ids`: JSON，关联题目ID列表
- `auto_score`: BOOLEAN，是否自动评分（客观题）
- `publish_answer`: BOOLEAN，是否公布答案
- `answer_publish_time`: DATETIME，答案公布时间

#### 2.4 页面结构

**作业列表页 (`/teacher/homework`)** - 复用现有任务管理页，优化

新增筛选条件：
- 按作业状态筛选（进行中/已截止/已结束）

新增列表字段：
- 完成率（已提交人数/班级总人数）
- 平均分

新增操作按钮：
- 查看提交情况
- 批量批阅
- 公布答案
- 结束作业

**作业创建/编辑页 (`/teacher/homework/create` 或 `/teacher/homework/:id/edit`)**

表单字段：
- 作业标题（必填，最长200字符）
- 书籍名称（必填，最长200字符）
- 作业描述（选填，富文本编辑器）
- 班级（必选，下拉选择教师所带班级）
- 截止时间（必选，日期时间选择器）
- 最少字数要求（选填，默认0）
- 关联题目（选填，多选）
  - 从题库选择题目
  - 显示题目标题、类型、难度
  - 可拖拽排序
- 自动评分（选填，开关，仅客观题有效）
- 公布答案（选填，开关）
- 答案公布时间（选填，日期时间选择器，需晚于截止时间）

校验规则：
- 作业标题不能为空
- 书籍名称不能为空
- 班级不能为空
- 截止时间不能早于当前时间
- 答案公布时间必须晚于截止时间
- 如果选择自动评分，必须全部是客观题（单选/多选/判断）

**作业提交情况页 (`/teacher/homework/:id/submissions`)**

显示内容：
- 作业基本信息
- 完成统计
  - 已提交人数/班级总人数
  - 完成率
  - 平均分（已批阅的）
  - 平均字数
- 学生提交列表

学生提交列表字段：
- 学生姓名
- 学号
- 提交状态（未提交/已提交/已批阅）
- 报告字数
- 答题得分（如有题目）
- 报告得分（如有批阅）
- 总分
- 提交时间
- 操作按钮（查看详情/批阅/催交）

筛选条件：
- 按提交状态筛选
- 按学生姓名搜索

操作按钮：
- 批量批阅（选中多个已提交的）
- 导出提交情况（Excel）
- 批量催交（选中未提交的，发送通知）

**批量批阅页 (`/teacher/homework/:id/batch-review`)**

显示内容：
- 作业基本信息
- 待批阅报告列表（左侧）
  - 学生姓名
  - 报告字数
  - 点击切换到该报告
- 当前报告详情（右侧）
  - 学生信息
  - 报告内容（Markdown渲染）
  - AI对话记录（可展开）
  - 答题情况（如有）
  - 批阅表单
    - 报告得分（0-100）
    - 评语（富文本编辑器）
    - 保存并下一篇（快捷键：Ctrl+Enter）

快捷键：
- ← 上一篇
- → 下一篇
- Ctrl+Enter 保存并下一篇

#### 2.5 交互流程

**正常流程 - 布置作业**
1. 教师进入作业列表页
2. 点击"布置作业"按钮
3. 填写作业标题和书籍名称
4. 选择班级
5. 设置截止时间
6. 从题库选择题目（可选）
7. 设置是否自动评分和公布答案
8. 点击"发布"按钮
9. 系统校验数据
10. 保存成功，返回列表页
11. 学生端可看到新作业

**正常流程 - 批量批阅**
1. 教师进入作业提交情况页
2. 点击"批量批阅"按钮
3. 系统加载所有已提交未批阅的报告
4. 显示第一篇报告
5. 教师阅读报告，打分，写评语
6. 按 Ctrl+Enter 保存并跳转到下一篇
7. 重复步骤5-6，直到全部批阅完成
8. 系统提示"批阅完成"
9. 返回提交情况页

**正常流程 - 催交作业**
1. 教师进入作业提交情况页
2. 筛选"未提交"状态
3. 勾选要催交的学生（或全选）
4. 点击"批量催交"按钮
5. 系统发送通知给选中的学生
6. 显示"催交成功"提示

**异常流程**
- 截止时间早于当前时间 → 提示"截止时间不能早于当前时间"
- 选择自动评分但有主观题 → 提示"自动评分仅支持客观题"
- 答案公布时间早于截止时间 → 提示"答案公布时间必须晚于截止时间"
- 批阅时报告已被删除 → 提示"报告不存在"，跳过该报告

#### 2.6 验收标准（AC）
- AC-041: 教师只能为自己所带班级布置作业
- AC-042: 作业发布后，学生端立即可见
- AC-043: 自动评分功能仅对客观题有效，主观题需手动批阅
- AC-044: 批量批阅支持快捷键操作，提高效率
- AC-045: 催交功能发送站内通知给学生
- AC-046: 作业完成率和平均分实时更新

---

### 3. 数据导出

#### 3.1 功能描述
教师可以导出班级学生的学习数据，包括阅读记录、答题记录、成绩单等，支持Excel和PDF格式。

#### 3.2 用户故事
- **US-033**: As a 教师, I want to 导出学生成绩单, So that 向家长汇报
- **US-034**: As a 教师, I want to 导出班级学习报告, So that 进行教学分析
- **US-035**: As a 教师, I want to 导出作业完成情况, So that 存档备查
- **US-036**: As a 教师, I want to 自定义导出字段, So that 满足不同需求

#### 3.3 页面结构

**数据导出页 (`/teacher/export`)**

**3.3.1 导出类型选择**

选项：
- 学生成绩单
- 班级学习报告
- 作业完成情况
- 答题记录
- 阅读记录
- 自定义导出

**3.3.2 导出参数设置**

根据导出类型显示不同参数：

**学生成绩单**
- 选择班级（必选）
- 选择学生（可多选，默认全部）
- 时间范围（必选）
- 包含内容（多选）
  - 阅读报告统计
  - 答题统计
  - AI对话统计
  - 学习趋势图表
- 导出格式（Excel/PDF）

**班级学习报告**
- 选择班级（必选）
- 时间范围（必选）
- 包含内容（多选）
  - 班级概况
  - 学生排行榜
  - 阅读统计
  - 答题统计
  - 学习趋势分析
- 导出格式（Excel/PDF）

**作业完成情况**
- 选择作业（必选，下拉选择）
- 包含内容（多选）
  - 学生提交列表
  - 批阅详情
  - 答题详情
  - 统计图表
- 导出格式（Excel/PDF）

**答题记录**
- 选择班级（必选）
- 选择学生（可多选，默认全部）
- 时间范围（必选）
- 题目类型（可多选，默认全部）
- 正确/错误（可选）
- 导出格式（Excel）

**阅读记录**
- 选择班级（必选）
- 选择学生（可多选，默认全部）
- 时间范围（必选）
- 批阅状态（可选）
- 导出格式（Excel）

**自定义导出**
- 选择数据表（学生/阅读记录/答题记录/AI对话）
- 选择字段（多选）
- 筛选条件（动态表单）
- 排序方式
- 导出格式（Excel/CSV）

**3.3.3 导出预览**

显示内容：
- 导出记录数
- 预计文件大小
- 预计生成时间
- 前10条数据预览（表格）

操作按钮：
- 确认导出
- 返回修改

**3.3.4 导出历史**

列表字段：
- 导出类型
- 导出参数（简要）
- 记录数
- 文件大小
- 导出时间
- 状态（生成中/已完成/失败）
- 操作按钮（下载/删除）

保留时间：7天

#### 3.4 交互流程

**正常流程 - 导出学生成绩单**
1. 教师进入数据导出页
2. 选择"学生成绩单"
3. 选择班级
4. 选择学生（或全部）
5. 设置时间范围
6. 勾选包含内容
7. 选择导出格式（Excel）
8. 点击"预览"按钮
9. 系统查询数据，显示预览
10. 确认无误，点击"确认导出"
11. 系统生成Excel文件
12. 显示进度条
13. 生成完成，自动下载文件

**正常流程 - 导出班级学习报告（PDF）**
1. 教师选择"班级学习报告"
2. 选择班级和时间范围
3. 勾选包含内容（含图表）
4. 选择导出格式（PDF）
5. 点击"预览"
6. 系统生成PDF预览
7. 确认导出
8. 系统生成PDF文件（含封面、目录、图表）
9. 自动下载

**异常流程**
- 数据量过大（>10000条）→ 提示"数据量过大，请缩小范围或使用自定义导出"
- 生成失败 → 提示"导出失败，请稍后重试"，记录到导出历史
- 文件过大（>50MB）→ 提示"文件过大，建议分批导出"

#### 3.5 导出文件格式

**Excel格式 - 学生成绩单**

Sheet1: 学生基本信息
- 学号、姓名、班级、注册时间

Sheet2: 阅读统计
- 学号、姓名、阅读报告数、平均字数、平均得分

Sheet3: 答题统计
- 学号、姓名、答题次数、正确率、平均用时

Sheet4: 详细记录（可选）
- 学号、姓名、书籍名称、报告字数、得分、提交时间

**PDF格式 - 班级学习报告**

结构：
1. 封面（班级名称、时间范围、生成时间）
2. 目录
3. 班级概况（学生人数、活跃度、平均成绩）
4. 学生排行榜（TOP 10）
5. 阅读统计（图表+表格）
6. 答题统计（图表+表格）
7. 学习趋势分析（折线图）
8. 附录（详细数据表）

#### 3.6 验收标准（AC）
- AC-047: 教师只能导出自己班级的数据
- AC-048: 导出数据量限制为10000条，超过需分批导出
- AC-049: Excel格式支持多Sheet，数据分类清晰
- AC-050: PDF格式包含封面、目录、图表，排版美观
- AC-051: 导出历史保留7天，自动清理
- AC-052: 导出过程显示进度条，可取消
- AC-053: 导出文件命名规范：类型_班级_时间范围_生成时间.xlsx

---

## 学生端功能补充

### 1. 错题本

#### 1.1 功能描述
自动收集学生答错的题目，支持查看、复习、重做，帮助学生巩固薄弱知识点。

#### 1.2 用户故事
- **US-037**: As a 学生, I want to 查看我的错题, So that 我可以复习巩固
- **US-038**: As a 学生, I want to 重做错题, So that 检验学习效果
- **US-039**: As a 学生, I want to 按类型筛选错题, So that 针对性复习
- **US-040**: As a 学生, I want to 移除已掌握的错题, So that 聚焦薄弱点

#### 1.3 数据结构

**错题本表 (wrong_question)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| student_id | INT | 学生ID | 外键 student.id |
| question_id | INT | 题目ID | 外键 question.id |
| answer_record_id | INT | 答题记录ID | 外键 answer_record.id |
| wrong_count | INT | 错误次数 | 默认1 |
| last_wrong_time | DATETIME | 最后错误时间 | 自动 |
| is_mastered | BOOLEAN | 是否已掌握 | 默认false |
| mastered_time | DATETIME | 掌握时间 | 选填 |
| note | TEXT | 学生笔记 | 选填 |
| created_at | DATETIME | 创建时间 | 自动 |

**索引设计**
- idx_student: (student_id)
- idx_question: (question_id)
- idx_is_mastered: (is_mastered)
- unique_student_question: (student_id, question_id) 唯一索引

#### 1.4 页面结构

**错题本页 (`/student/wrong-questions`)**

**1.4.1 统计卡片**
- 错题总数
- 未掌握错题数
- 本周新增错题数
- 平均错误次数

**1.4.2 筛选条件**
- 按题目类型筛选（单选/多选/判断/填空/简答）
- 按难度筛选（简单/中等/困难）
- 按分类筛选（阅读理解/文学常识等）
- 按掌握状态筛选（全部/未掌握/已掌握）
- 按错误次数排序（升序/降序）

**1.4.3 错题列表**

列表项显示：
- 题目标题（可展开查看完整内容）
- 题目类型标签
- 难度标签
- 分类标签
- 错误次数（红色徽章）
- 最后错误时间
- 掌握状态（已掌握显示绿色勾）
- 操作按钮

操作按钮：
- 查看详情
- 重做
- 标记为已掌握
- 添加笔记
- 移除

**错题详情弹窗**

显示内容：
- 题目完整内容（Markdown渲染）
- 选项（如有）
- 我的错误答案（红色标注）
- 正确答案（绿色标注）
- 答案解析
- 错误历史（时间、答案）
- 我的笔记（可编辑）

操作按钮：
- 重做此题
- 标记为已掌握
- 保存笔记
- 关闭

**重做题目页 (`/student/wrong-questions/:id/redo`)**

显示内容：
- 题目内容
- 答题区域（根据题目类型）
- 提交按钮

提交后：
- 显示正确/错误
- 显示正确答案和解析
- 如果正确，提示"是否标记为已掌握？"
- 如果错误，错误次数+1，更新最后错误时间

#### 1.5 交互流程

**正常流程 - 查看错题**
1. 学生进入错题本页
2. 系统加载学生的错题列表
3. 显示统计卡片和错题列表
4. 学生可筛选和排序
5. 点击某题的"查看详情"
6. 弹出详情弹窗
7. 查看题目、答案、解析

**正常流程 - 重做错题**
1. 学生在错题列表中点击"重做"
2. 跳转到重做题目页
3. 学生答题
4. 点击"提交"按钮
5. 系统判断正确/错误
6. 显示结果和解析
7. 如果正确，弹出提示"恭喜答对！是否标记为已掌握？"
8. 学生选择"是"，系统更新掌握状态
9. 返回错题本页

**正常流程 - 添加笔记**
1. 学生在错题详情弹窗中
2. 在笔记区域输入内容
3. 点击"保存笔记"按钮
4. 系统保存笔记
5. 显示"保存成功"提示

**自动流程 - 错题收集**
1. 学生答题时答错
2. 系统自动检查该题是否已在错题本
3. 如果不在，创建错题记录
4. 如果已在，错误次数+1，更新最后错误时间
5. 如果该题之前标记为已掌握，重置为未掌握

**异常流程**
- 题目已被删除 → 提示"题目不存在"，从错题本移除
- 重做时网络中断 → 提示"提交失败，请检查网络"
- 笔记过长（>1000字）→ 提示"笔记不能超过1000字"

#### 1.6 验收标准（AC）
- AC-054: 答错题目自动加入错题本
- AC-055: 同一题目多次答错，错误次数累加
- AC-056: 重做答对后可标记为已掌握
- AC-057: 已掌握的题目再次答错，重置为未掌握
- AC-058: 支持为每道错题添加个人笔记
- AC-059: 错题列表支持多维度筛选和排序

---

### 2. 排行榜

#### 2.1 功能描述
展示学生在班级、年级、全校的排名，包括阅读量、答题数、正确率等维度，激励学生学习。

#### 2.2 用户故事
- **US-041**: As a 学生, I want to 查看班级排行榜, So that 了解我在班级的位置
- **US-042**: As a 学生, I want to 查看年级排行榜, So that 与同年级同学比较
- **US-043**: As a 学生, I want to 查看多个维度的排行, So that 发现自己的优势
- **US-044**: As a 学生, I want to 查看排行榜趋势, So that 看到自己的进步

#### 2.3 数据结构

**排行榜缓存表 (ranking_cache)**

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INT | 主键 | 自增 |
| ranking_type | VARCHAR(50) | 排行类型 | class/grade/school |
| dimension | VARCHAR(50) | 排行维度 | reading/answer/correct_rate/score |
| scope | VARCHAR(100) | 范围 | 如"三年级5班"、"三年级" |
| time_range | VARCHAR(20) | 时间范围 | week/month/all |
| ranking_data | JSON | 排行数据 | 学生ID、姓名、数值、排名 |
| updated_at | DATETIME | 更新时间 | 自动 |

**索引设计**
- idx_type_dimension: (ranking_type, dimension)
- idx_scope: (scope)
- idx_time_range: (time_range)

说明：排行榜数据每小时更新一次，存储在缓存表中，避免实时计算影响性能。

#### 2.4 页面结构

**排行榜页 (`/student/ranking`)**

**2.4.1 Tab切换**
- 班级排行
- 年级排行
- 全校排行

**2.4.2 维度选择**
- 阅读量（阅读报告数）
- 答题数
- 答题正确率
- 综合得分（加权计算）

**2.4.3 时间范围选择**
- 本周
- 本月
- 总榜

**2.4.4 排行榜列表**

列表项显示：
- 排名（前3名显示金银铜牌图标）
- 学生姓名（自己高亮显示）
- 班级（年级榜和全校榜显示）
- 数值（根据维度显示）
  - 阅读量：X篇
  - 答题数：X题
  - 正确率：X%
  - 综合得分：X分
- 趋势（相比上期排名变化，↑↓→）

分页：每页20条

**2.4.5 我的排名卡片**

固定在顶部，显示：
- 我的排名
- 我的数值
- 排名变化趋势
- 距离上一名的差距
- 超越百分比（如"超越了85%的同学"）

**2.4.6 排名趋势图**

显示内容：
- 折线图：近4周我的排名变化
- 柱状图：近4周我的数值变化

#### 2.5 交互流程

**正常流程 - 查看班级排行榜**
1. 学生进入排行榜页
2. 默认显示"班级排行"Tab
3. 默认维度"阅读量"，时间范围"本月"
4. 系统加载排行榜数据
5. 显示排行榜列表和我的排名卡片
6. 学生可切换维度和时间范围
7. 系统重新加载数据

**正常流程 - 查看排名趋势**
1. 学生在排行榜页
2. 向下滚动到趋势图区域
3. 查看近4周排名和数值变化
4. Hover图表查看具体数据

**异常流程**
- 学生无班级信息 → 班级排行显示"暂无数据"
- 排行榜数据未生成 → 显示"数据生成中，请稍后刷新"
- 学生未上榜（排名>100）→ 显示"未上榜，继续努力！"

#### 2.6 排名计算规则

**阅读量排名**
- 统计时间范围内提交的阅读报告数
- 相同数量按提交时间排序（早的在前）

**答题数排名**
- 统计时间范围内答题次数
- 相同数量按答题时间排序（早的在前）

**答题正确率排名**
- 统计时间范围内答题正确率
- 至少答题10题才参与排名
- 相同正确率按答题数排序（多的在前）

**综合得分排名**
- 综合得分 = 阅读量×10 + 答题数×5 + 正确率×100 + 报告平均分×2
- 按综合得分降序排列

**排名更新频率**
- 每小时更新一次
- 凌晨2点全量重新计算

#### 2.7 验收标准（AC）
- AC-060: 排行榜支持班级、年级、全校三个范围
- AC-061: 支持4个维度的排名（阅读量/答题数/正确率/综合得分）
- AC-062: 支持3个时间范围（本周/本月/总榜）
- AC-063: 前3名显示金银铜牌图标
- AC-064: 自己的排名高亮显示
- AC-065: 显示排名变化趋势（↑↓→）
- AC-066: 排行榜数据每小时更新一次
- AC-067: 答题正确率排名要求至少答题10题

---

## 数据结构设计

### 新增数据表汇总

#### 1. 文章表 (article)

```sql
CREATE TABLE article (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL COMMENT '文章标题',
    author VARCHAR(50) DEFAULT '' COMMENT '作者',
    content TEXT NOT NULL COMMENT '文章内容',
    category VARCHAR(50) DEFAULT '' COMMENT '分类',
    word_count INT DEFAULT 0 COMMENT '字数',
    status INT DEFAULT 0 COMMENT '状态: 0草稿 1待审核 2已发布 3已下架',
    read_count INT DEFAULT 0 COMMENT '阅读次数',
    audit_user_id INT COMMENT '审核人ID',
    audit_time DATETIME COMMENT '审核时间',
    audit_comment TEXT COMMENT '审核意见',
    creator_id INT NOT NULL COMMENT '创建人ID',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_category (category),
    INDEX idx_creator (creator_id),
    FOREIGN KEY (creator_id) REFERENCES sys_user(id) ON DELETE CASCADE,
    FOREIGN KEY (audit_user_id) REFERENCES sys_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文章表';
```

#### 2. 题目表 (question)

```sql
CREATE TABLE question (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(500) NOT NULL COMMENT '题目标题',
    content TEXT NOT NULL COMMENT '题目内容',
    type INT NOT NULL COMMENT '题目类型: 0单选 1多选 2判断 3填空 4简答',
    options JSON COMMENT '选项',
    answer TEXT NOT NULL COMMENT '参考答案',
    analysis TEXT COMMENT '答案解析',
    difficulty INT DEFAULT 2 COMMENT '难度: 1简单 2中等 3困难',
    category VARCHAR(50) DEFAULT '' COMMENT '分类',
    book_name VARCHAR(200) DEFAULT '' COMMENT '关联书籍',
    creator_id INT NOT NULL COMMENT '创建人ID',
    status INT DEFAULT 0 COMMENT '状态: 0草稿 1待审核 2已发布 3已下架',
    audit_user_id INT COMMENT '审核人ID',
    audit_time DATETIME COMMENT '审核时间',
    audit_comment TEXT COMMENT '审核意见',
    use_count INT DEFAULT 0 COMMENT '使用次数',
    correct_rate FLOAT DEFAULT 0 COMMENT '正确率',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_category (category),
    INDEX idx_difficulty (difficulty),
    INDEX idx_creator (creator_id),
    INDEX idx_book (book_name),
    FOREIGN KEY (creator_id) REFERENCES sys_user(id) ON DELETE CASCADE,
    FOREIGN KEY (audit_user_id) REFERENCES sys_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='题目表';
```

#### 3. 答题记录表 (answer_record)

```sql
CREATE TABLE answer_record (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL COMMENT '学生ID',
    question_id INT NOT NULL COMMENT '题目ID',
    task_id INT COMMENT '任务ID',
    student_answer TEXT NOT NULL COMMENT '学生答案',
    is_correct BOOLEAN DEFAULT FALSE COMMENT '是否正确',
    score FLOAT DEFAULT 0 COMMENT '得分',
    time_spent INT DEFAULT 0 COMMENT '答题用时(秒)',
    answer_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '答题时间',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_student (student_id),
    INDEX idx_question (question_id),
    INDEX idx_task (task_id),
    INDEX idx_answer_time (answer_time),
    INDEX idx_is_correct (is_correct),
    FOREIGN KEY (student_id) REFERENCES student(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES question(id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES reading_task(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='答题记录表';
```

#### 4. 班级表 (class)

```sql
CREATE TABLE class (
    id INT PRIMARY KEY AUTO_INCREMENT,
    grade VARCHAR(20) NOT NULL COMMENT '年级',
    class_num VARCHAR(20) NOT NULL COMMENT '班级号',
    class_name VARCHAR(50) NOT NULL COMMENT '完整班级名',
    head_teacher_id INT COMMENT '班主任ID',
    student_count INT DEFAULT 0 COMMENT '学生人数',
    description TEXT COMMENT '班级描述',
    status INT DEFAULT 1 COMMENT '状态: 0停用 1启用',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_grade (grade),
    INDEX idx_class_name (class_name),
    INDEX idx_head_teacher (head_teacher_id),
    UNIQUE KEY unique_grade_class (grade, class_num),
    FOREIGN KEY (head_teacher_id) REFERENCES sys_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='班级表';
```

#### 5. 活动日志表 (activity_log)

```sql
CREATE TABLE activity_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_type VARCHAR(20) NOT NULL COMMENT '用户类型: student/teacher/admin',
    user_id INT NOT NULL COMMENT '用户ID',
    action VARCHAR(50) NOT NULL COMMENT '行为类型: login/logout/read/answer/chat',
    detail JSON COMMENT '行为详情',
    ip VARCHAR(50) COMMENT 'IP地址',
    user_agent VARCHAR(500) COMMENT '浏览器信息',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user (user_type, user_id),
    INDEX idx_action (action),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='活动日志表';
```

#### 6. AI成本记录表 (ai_cost_log)

```sql
CREATE TABLE ai_cost_log (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL COMMENT '学生ID',
    chat_id VARCHAR(100) NOT NULL COMMENT '对话ID',
    model VARCHAR(50) DEFAULT '' COMMENT '模型名称',
    prompt_tokens INT DEFAULT 0 COMMENT '输入token数',
    completion_tokens INT DEFAULT 0 COMMENT '输出token数',
    total_tokens INT DEFAULT 0 COMMENT '总token数',
    cost DECIMAL(10,6) DEFAULT 0 COMMENT '成本(元)',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_student (student_id),
    INDEX idx_created (created_at),
    FOREIGN KEY (student_id) REFERENCES student(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI成本记录表';
```

#### 7. 系统配置表 (system_config)

```sql
CREATE TABLE system_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_key VARCHAR(100) NOT NULL UNIQUE COMMENT '配置键',
    config_value TEXT NOT NULL COMMENT '配置值',
    config_type VARCHAR(20) DEFAULT 'string' COMMENT '配置类型: string/int/float/bool/json',
    description VARCHAR(500) COMMENT '配置说明',
    is_public BOOLEAN DEFAULT FALSE COMMENT '是否公开',
    updated_by INT COMMENT '更新人ID',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_config_key (config_key),
    FOREIGN KEY (updated_by) REFERENCES sys_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';
```

#### 8. 错题本表 (wrong_question)

```sql
CREATE TABLE wrong_question (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL COMMENT '学生ID',
    question_id INT NOT NULL COMMENT '题目ID',
    answer_record_id INT NOT NULL COMMENT '答题记录ID',
    wrong_count INT DEFAULT 1 COMMENT '错误次数',
    last_wrong_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '最后错误时间',
    is_mastered BOOLEAN DEFAULT FALSE COMMENT '是否已掌握',
    mastered_time DATETIME COMMENT '掌握时间',
    note TEXT COMMENT '学生笔记',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_student (student_id),
    INDEX idx_question (question_id),
    INDEX idx_is_mastered (is_mastered),
    UNIQUE KEY unique_student_question (student_id, question_id),
    FOREIGN KEY (student_id) REFERENCES student(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES question(id) ON DELETE CASCADE,
    FOREIGN KEY (answer_record_id) REFERENCES answer_record(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='错题本表';
```

#### 9. 排行榜缓存表 (ranking_cache)

```sql
CREATE TABLE ranking_cache (
    id INT PRIMARY KEY AUTO_INCREMENT,
    ranking_type VARCHAR(50) NOT NULL COMMENT '排行类型: class/grade/school',
    dimension VARCHAR(50) NOT NULL COMMENT '排行维度: reading/answer/correct_rate/score',
    scope VARCHAR(100) NOT NULL COMMENT '范围',
    time_range VARCHAR(20) NOT NULL COMMENT '时间范围: week/month/all',
    ranking_data JSON NOT NULL COMMENT '排行数据',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_type_dimension (ranking_type, dimension),
    INDEX idx_scope (scope),
    INDEX idx_time_range (time_range)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='排行榜缓存表';
```

### 现有表字段补充

#### reading_task 表新增字段

```sql
ALTER TABLE reading_task
ADD COLUMN question_ids JSON COMMENT '关联题目ID列表',
ADD COLUMN auto_score BOOLEAN DEFAULT FALSE COMMENT '是否自动评分',
ADD COLUMN publish_answer BOOLEAN DEFAULT FALSE COMMENT '是否公布答案',
ADD COLUMN answer_publish_time DATETIME COMMENT '答案公布时间';
```

#### student 表新增字段（可选）

```sql
ALTER TABLE student
ADD COLUMN avatar VARCHAR(500) DEFAULT '' COMMENT '头像URL',
ADD COLUMN last_login_time DATETIME COMMENT '最后登录时间',
ADD COLUMN total_study_time INT DEFAULT 0 COMMENT '累计学习时长(分钟)';
```

---

## 优先级排序

### P0 - 必须有（核心功能，第一期完成）

**管理后台**
1. 班级管理（US-013 ~ US-016）
   - 理由：基础数据管理，其他功能依赖班级信息
   - 工作量：3人日
   
2. 数据统计 - 基础版（US-017 ~ US-019）
   - 理由：运营必需，了解平台使用情况和成本
   - 工作量：5人日
   - 范围：日活、答题率、AI成本统计

**教师端**
3. 作业布置功能（US-029 ~ US-032）
   - 理由：核心教学功能，提升教学效率
   - 工作量：8人日
   - 包含：创建作业、查看提交、批量批阅

4. 学生学习情况详细页 - 基础版（US-025 ~ US-027）
   - 理由：教师了解学生的重要工具
   - 工作量：5人日
   - 范围：阅读记录、答题情况、基础统计

**学生端**
5. 错题本（US-037 ~ US-040）
   - 理由：提升学习效果，用户强需求
   - 工作量：6人日

**总计：27人日（约5-6周，2人并行开发）**

---

### P1 - 应该有（重要功能，第二期完成）

**管理后台**
6. 题目管理（US-005 ~ US-008）
   - 理由：丰富题库，支持作业功能
   - 工作量：8人日
   
7. 答题记录管理（US-009 ~ US-012）
   - 理由：数据分析和质量监控
   - 工作量：5人日

**教师端**
8. 数据导出（US-033 ~ US-036）
   - 理由：教师汇报和存档需求
   - 工作量：6人日

**学生端**
9. 排行榜（US-041 ~ US-044）
   - 理由：激励学习，提升活跃度
   - 工作量：5人日

**总计：24人日（约4-5周）**

---

### P2 - 可以有（增强功能，第三期完成）

**管理后台**
10. 文章管理（US-001 ~ US-004）
    - 理由：内容质量管控
    - 工作量：6人日

11. 系统配置（US-021 ~ US-024）
    - 理由：系统灵活性和可维护性
    - 工作量：4人日

**教师端**
12. 学生学习情况详细页 - 完整版（US-028）
    - 理由：更深入的学情分析
    - 工作量：3人日
    - 新增：学习趋势图表、能力维度分析

**总计：13人日（约2-3周）**

---

### P3 - 最好有（优化功能，后续迭代）

**管理后台**
13. 数据统计 - 完整版（US-020）
    - 理由：更全面的数据分析
    - 工作量：4人日
    - 新增：内容统计、导出报表

**教师端**
14. 数据导出 - 高级功能
    - 理由：满足特殊需求
    - 工作量：3人日
    - 新增：自定义导出、PDF报表

**学生端**
15. 排行榜 - 增强版
    - 理由：更丰富的激励机制
    - 工作量：2人日
    - 新增：排名趋势图、成就系统

**总计：9人日（约1-2周）**

---

## 开发排期建议

### 第一期（5-6周）- P0功能

**Week 1-2: 基础数据管理**
- 班级管理（后端API + 管理端页面）
- 数据库表设计和迁移
- 基础数据统计（后端API）

**Week 3-4: 教师端核心功能**
- 作业布置功能（后端API + 教师端页面）
- 学生学习详情页（基础版）
- 批量批阅功能

**Week 5-6: 学生端功能**
- 错题本（后端API + 学生端页面）
- 数据统计页面（管理端）
- 测试和优化

### 第二期（4-5周）- P1功能

**Week 7-8: 题目和答题管理**
- 题目管理（后端API + 管理端页面）
- 答题记录管理
- 题目审核流程

**Week 9-10: 教师端增强**
- 数据导出功能（基础版）
- 学生端排行榜
- 测试和优化

### 第三期（2-3周）- P2功能

**Week 11-12: 内容管理和系统配置**
- 文章管理
- 系统配置
- 学习详情页完整版

### 第四期（1-2周）- P3功能

**Week 13-14: 功能优化**
- 数据统计完整版
- 数据导出高级功能
- 排行榜增强版

---

## 验收标准

### 功能验收

#### 管理后台
- [ ] AC-018 ~ AC-023: 班级管理功能完整
- [ ] AC-024 ~ AC-029: 数据统计准确及时
- [ ] AC-007 ~ AC-012: 题目管理功能完整
- [ ] AC-013 ~ AC-017: 答题记录管理功能完整
- [ ] AC-001 ~ AC-006: 文章管理功能完整
- [ ] AC-030 ~ AC-035: 系统配置功能完整

#### 教师端
- [ ] AC-036 ~ AC-040: 学生学习详情页功能完整
- [ ] AC-041 ~ AC-046: 作业布置功能完整
- [ ] AC-047 ~ AC-053: 数据导出功能完整

#### 学生端
- [ ] AC-054 ~ AC-059: 错题本功能完整
- [ ] AC-060 ~ AC-067: 排行榜功能完整

### 性能验收

- [ ] 页面加载时间 < 2秒（首屏）
- [ ] 列表查询响应时间 < 1秒
- [ ] 数据导出（1000条）< 5秒
- [ ] 统计图表加载时间 < 3秒
- [ ] 并发支持：100用户同时在线

### 兼容性验收

- [ ] 浏览器：Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- [ ] 分辨率：1920×1080, 1366×768, 1280×720
- [ ] 移动端：iOS 13+, Android 8+（响应式适配）

### 安全性验收

- [ ] 所有API接口需要身份认证
- [ ] 权限控制：教师只能访问自己班级数据
- [ ] 敏感配置（密钥、密码）不显示明文
- [ ] SQL注入防护
- [ ] XSS攻击防护
- [ ] CSRF攻击防护

### 易用性验收

- [ ] 操作流程不超过3步
- [ ] 错误提示清晰明确
- [ ] 表单校验实时反馈
- [ ] 关键操作有二次确认
- [ ] 支持快捷键操作（批量批阅）

---

## 技术实现建议

### 后端API设计

#### 1. RESTful规范

```
GET    /api/articles          # 文章列表
POST   /api/articles          # 创建文章
GET    /api/articles/:id      # 文章详情
PUT    /api/articles/:id      # 更新文章
DELETE /api/articles/:id      # 删除文章
POST   /api/articles/:id/audit # 审核文章

GET    /api/questions         # 题目列表
POST   /api/questions         # 创建题目
GET    /api/questions/:id     # 题目详情
PUT    /api/questions/:id     # 更新题目
DELETE /api/questions/:id     # 删除题目

GET    /api/answer-records    # 答题记录列表
GET    /api/answer-records/:id # 答题记录详情
DELETE /api/answer-records/:id # 删除答题记录

GET    /api/classes           # 班级列表
POST   /api/classes           # 创建班级
GET    /api/classes/:id       # 班级详情
PUT    /api/classes/:id       # 更新班级
DELETE /api/classes/:id       # 删除班级

GET    /api/statistics/daily-active    # 日活统计
GET    /api/statistics/answer-rate     # 答题率统计
GET    /api/statistics/ai-cost         # AI成本统计

GET    /api/homework          # 作业列表
POST   /api/homework          # 创建作业
GET    /api/homework/:id/submissions # 作业提交情况
POST   /api/homework/:id/batch-review # 批量批阅

GET    /api/students/:id/learning # 学生学习详情
GET    /api/export/grades     # 导出成绩单
GET    /api/export/report     # 导出学习报告

GET    /api/wrong-questions   # 错题列表
POST   /api/wrong-questions/:id/redo # 重做错题
PUT    /api/wrong-questions/:id/master # 标记已掌握

GET    /api/ranking           # 排行榜
```

#### 2. 权限控制中间件

```python
# 示例代码
def require_role(*roles):
    """权限装饰器"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = get_current_user()
            if current_user.role not in roles:
                raise HTTPException(403, "权限不足")
            return await func(*args, **kwargs)
        return wrapper
    return decorator

# 使用示例
@router.get("/api/classes")
@require_role(0, 1, 2)  # 超管、管理员、教师
def list_classes():
    pass
```

#### 3. 数据统计优化

```python
# 使用定时任务更新统计数据
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

@scheduler.scheduled_job('cron', hour='*')  # 每小时执行
async def update_statistics():
    """更新统计数据"""
    # 更新日活数据
    await update_daily_active()
    # 更新答题统计
    await update_answer_statistics()
    # 更新排行榜
    await update_ranking_cache()
    # 更新题目使用次数和正确率
    await update_question_statistics()

scheduler.start()
```

### 前端实现建议

#### 1. 组件复用

```javascript
// 通用列表组件
<DataTable
  :columns="columns"
  :data="data"
  :loading="loading"
  :pagination="pagination"
  @page-change="handlePageChange"
  @filter-change="handleFilterChange"
/>

// 通用筛选组件
<FilterBar
  :filters="filters"
  @search="handleSearch"
  @reset="handleReset"
/>

// 通用导出组件
<ExportButton
  :export-type="exportType"
  :params="exportParams"
  @export="handleExport"
/>
```

#### 2. 状态管理（Pinia）

```javascript
// stores/statistics.js
export const useStatisticsStore = defineStore('statistics', {
  state: () => ({
    dailyActive: [],
    answerRate: {},
    aiCost: {},
    loading: false
  }),
  actions: {
    async fetchDailyActive(timeRange) {
      this.loading = true
      try {
        const res = await api.get('/api/statistics/daily-active', { params: { timeRange } })
        this.dailyActive = res.data
      } finally {
        this.loading = false
      }
    }
  }
})
```

#### 3. 图表封装（ECharts）

```javascript
// components/charts/LineChart.vue
<template>
  <div ref="chartRef" style="width: 100%; height: 400px"></div>
</template>

<script setup>
import * as echarts from 'echarts'
import { ref, onMounted, watch } from 'vue'

const props = defineProps({
  data: Array,
  xAxis: Array,
  title: String
})

const chartRef = ref(null)
let chart = null

onMounted(() => {
  chart = echarts.init(chartRef.value)
  updateChart()
})

watch(() => props.data, updateChart)

function updateChart() {
  const option = {
    title: { text: props.title },
    xAxis: { type: 'category', data: props.xAxis },
    yAxis: { type: 'value' },
    series: [{ data: props.data, type: 'line' }]
  }
  chart.setOption(option)
}
</script>
```

### 数据库优化建议

#### 1. 索引优化

```sql
-- 复合索引
CREATE INDEX idx_student_time ON answer_record(student_id, answer_time);
CREATE INDEX idx_question_correct ON answer_record(question_id, is_correct);

-- 覆盖索引
CREATE INDEX idx_ranking_cover ON ranking_cache(ranking_type, dimension, scope, time_range);
```

#### 2. 分区表（大数据量时）

```sql
-- 按月分区活动日志表
ALTER TABLE activity_log PARTITION BY RANGE (YEAR(created_at) * 100 + MONTH(created_at)) (
    PARTITION p202601 VALUES LESS THAN (202602),
    PARTITION p202602 VALUES LESS THAN (202603),
    PARTITION p202603 VALUES LESS THAN (202604),
    ...
);
```

#### 3. 定期清理

```sql
-- 清理30天前的活动日志
DELETE FROM activity_log WHERE created_at < DATE_SUB(NOW(), INTERVAL 30 DAY);

-- 清理7天前的导出历史
DELETE FROM export_history WHERE created_at < DATE_SUB(NOW(), INTERVAL 7 DAY);
```

---

## 风险评估

### 技术风险

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| 数据量过大导致查询慢 | 高 | 中 | 使用缓存、分页、索引优化 |
| 导出大文件超时 | 中 | 中 | 异步导出、分批处理 |
| 排行榜计算耗时 | 中 | 高 | 使用缓存表、定时更新 |
| AI成本统计不准确 | 高 | 低 | 每次调用记录token数 |

### 业务风险

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| 教师权限控制不严 | 高 | 中 | 严格校验班级权限 |
| 学生作弊（查看答案） | 中 | 中 | 答案延迟公布、防复制 |
| 排行榜引发攀比 | 低 | 中 | 可选择隐藏排名 |
| 错题本数据过多 | 低 | 低 | 支持清空已掌握 |

### 性能风险

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| 并发批阅导致冲突 | 中 | 低 | 乐观锁、状态检查 |
| 统计图表加载慢 | 中 | 中 | 数据预聚合、懒加载 |
| 导出阻塞主线程 | 高 | 中 | 异步任务队列 |

---

## 附录

### A. 术语表

| 术语 | 说明 |
|------|------|
| PRD | Product Requirements Document，产品需求文档 |
| US | User Story，用户故事 |
| AC | Acceptance Criteria，验收标准 |
| P0-P3 | 优先级等级，P0最高 |
| MoSCoW | Must/Should/Could/Won't，优先级模型 |
| CRUD | Create/Read/Update/Delete，增删改查 |
| SSE | Server-Sent Events，服务器推送事件 |
| JWT | JSON Web Token，身份认证令牌 |

### B. 参考资料

- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [Vue 3 官方文档](https://vuejs.org/)
- [Element Plus 组件库](https://element-plus.org/)
- [ECharts 图表库](https://echarts.apache.org/)
- [SQLAlchemy ORM](https://www.sqlalchemy.org/)

### C. 联系方式

- 产品经理: Luna 🌙
- 技术总监: Athena ⚡
- 项目路径: /Users/rbl/ai-reading

---

**文档结束**

