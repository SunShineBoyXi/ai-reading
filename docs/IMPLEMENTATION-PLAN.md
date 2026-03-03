# 🚀 AI阅读平台优化实施计划

## 📅 实施时间：2026-03-02

## 🎯 目标

基于 BUSINESS-REDESIGN.md 的设计方案，完成以下优化：

1. **三端分离**：管理端、教师端、学生端
2. **核心流程**：AI对话 → 生成报告 → 提交 → 批阅
3. **新增功能**：阅读任务、报告管理、批阅系统

---

## 📊 当前架构

```
frontend/
├── admin/          # 管理端（包含管理员+教师功能）
└── student/        # 学生端
```

## 🎯 目标架构

```
frontend/
├── admin/          # 管理端（超级管理员、管理员）
├── teacher/        # 教师端（教师）- 新建
└── student/        # 学生端（学生）- 优化
```

---

## 📋 Phase 1: 后端优化（优先）

### 1.1 数据库迁移

**新增表：**
- `reading_task` - 阅读任务表

**优化表：**
- `reading_record` - 新增字段
  - `task_id` - 关联任务ID
  - `app_id` - 使用的智能体ID
  - `word_count` - 报告字数
  - `comment` - 老师评语
  - `is_reviewed` - 是否已批阅
  - `reviewer_id` - 批阅人ID
  - `reviewed_at` - 批阅时间
  - `status` - 状态（0草稿 1已提交 2已批阅）
  - `submitted_at` - 提交时间

### 1.2 新增API

**阅读报告相关：**
- `POST /api/chat/generate-report` - AI生成报告
- `PUT /api/reading-records/{id}/submit` - 提交报告
- `PUT /api/reading-records/{id}/review` - 批阅报告
- `GET /api/reading-records/my-reports` - 学生查看自己的报告

**阅读任务相关：**
- `GET /api/reading-tasks` - 任务列表
- `POST /api/reading-tasks` - 创建任务
- `PUT /api/reading-tasks/{id}` - 更新任务
- `DELETE /api/reading-tasks/{id}` - 删除任务
- `GET /api/reading-tasks/{id}/submissions` - 查看任务提交情况

### 1.3 优化现有API

- `POST /srms/readingreport/search` - 增加status筛选
- `GET /srms/class-reports/search` - 改名为 `/api/reading-records/pending-review`

---

## 📋 Phase 2: 学生端优化

### 2.1 新增页面

**我的报告页（/reports）**
- 报告列表（草稿、已提交、已批阅）
- 查看报告详情
- 编辑草稿
- 提交报告
- 查看批阅结果（分数+评语）

**我的任务页（/tasks）**
- 任务列表
- 任务详情
- 开始任务（跳转到AI对话）

**班级讨论页（/discussions）**
- 讨论列表
- 讨论详情
- 发送消息

### 2.2 优化现有页面

**AI对话页（/chat/:agentId）**
- 新增"生成报告"按钮
- 点击后调用AI生成报告草稿
- 跳转到报告编辑页

**首页（/home）**
- 新增"我的任务"模块
- 新增"班级讨论"入口

---

## 📋 Phase 3: 教师端开发（新建）

### 3.1 项目结构

```
frontend/teacher/
├── src/
│   ├── views/
│   │   ├── Login.vue           # 登录页
│   │   ├── Layout.vue          # 布局
│   │   ├── Dashboard.vue       # 数据概览
│   │   ├── Tasks.vue           # 阅读任务管理
│   │   ├── PendingReview.vue   # 待批阅报告
│   │   ├── ReviewDetail.vue    # 批阅页面
│   │   ├── Students.vue        # 学生管理
│   │   ├── Discussions.vue     # 班级讨论
│   │   └── Statistics.vue      # 数据统计
│   ├── api/
│   ├── router/
│   ├── store/
│   └── utils/
├── package.json
└── vite.config.js
```

### 3.2 核心页面

**Dashboard（数据概览）**
- 班级概览（学生数、阅读数、待批阅数）
- 近30天阅读趋势
- 智能体使用占比

**阅读任务管理**
- 任务列表
- 创建任务（书籍、要求、截止日期）
- 查看提交情况
- 编辑/删除任务

**待批阅报告**
- 报告列表（按班级筛选）
- 查看报告内容
- 查看AI对话记录
- 批阅（打分+评语）

**学生管理**
- 学生列表（只看自己班级）
- 添加/编辑学生
- 批量导入

**班级讨论**
- 创建讨论
- 查看讨论内容
- 管理讨论（置顶、删除）

---

## 📋 Phase 4: 管理端优化

### 4.1 功能调整

**保留功能：**
- 用户管理（超管、管理员、教师、家长）
- 系统配置
- 全局数据统计

**移除功能（迁移到教师端）：**
- 学生管理 → 教师端
- 阅读记录管理 → 教师端
- 班级讨论管理 → 教师端

### 4.2 权限控制

- 超级管理员（role=0）：所有权限
- 管理员（role=1）：管理教师和家长
- 教师（role=2）：只能访问教师端
- 家长（role=3）：只读权限

---

## 📋 Phase 5: 部署配置

### 5.1 Nginx配置

```nginx
server {
    listen 80;
    server_name _;

    # 后端API
    location /api/ {
        proxy_pass http://backend:8080/api/;
    }
    
    location /user/ {
        proxy_pass http://backend:8080/user/;
    }
    
    location /srms/ {
        proxy_pass http://backend:8080/srms/;
    }

    # 管理端
    location /admin/ {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /admin/index.html;
    }

    # 教师端（新增）
    location /teacher/ {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /teacher/index.html;
    }

    # 学生端（默认）
    location / {
        root /usr/share/nginx/html/student;
        try_files $uri $uri/ /index.html;
    }
}
```

### 5.2 Docker配置

```dockerfile
# Dockerfile.frontend
FROM node:18 AS builder

# 构建管理端
WORKDIR /app/admin
COPY frontend/admin/package*.json ./
RUN npm install
COPY frontend/admin/ ./
RUN npm run build

# 构建教师端
WORKDIR /app/teacher
COPY frontend/teacher/package*.json ./
RUN npm install
COPY frontend/teacher/ ./
RUN npm run build

# 构建学生端
WORKDIR /app/student
COPY frontend/student/package*.json ./
RUN npm install
COPY frontend/student/ ./
RUN npm run build

# Nginx
FROM nginx:alpine
COPY --from=builder /app/admin/dist /usr/share/nginx/html/admin
COPY --from=builder /app/teacher/dist /usr/share/nginx/html/teacher
COPY --from=builder /app/student/dist /usr/share/nginx/html/student
COPY nginx.conf /etc/nginx/conf.d/default.conf
```

---

## 🗓️ 实施时间表

### Day 1（今天）
- [x] 完成业务设计方案
- [ ] Phase 1.1: 数据库迁移
- [ ] Phase 1.2: 新增后端API
- [ ] Phase 1.3: 优化现有API

### Day 2
- [ ] Phase 2: 学生端优化
  - [ ] 我的报告页
  - [ ] AI对话页优化
  - [ ] 首页优化

### Day 3
- [ ] Phase 3: 教师端开发
  - [ ] 项目初始化
  - [ ] Dashboard
  - [ ] 阅读任务管理
  - [ ] 待批阅报告

### Day 4
- [ ] Phase 3: 教师端开发（续）
  - [ ] 批阅页面
  - [ ] 学生管理
  - [ ] 班级讨论
- [ ] Phase 4: 管理端优化

### Day 5
- [ ] Phase 5: 部署配置
- [ ] 全流程测试
- [ ] Bug修复
- [ ] 文档更新

---

## ✅ 验收标准

### 学生端
- [ ] 可以与AI对话
- [ ] 可以生成报告草稿
- [ ] 可以编辑和提交报告
- [ ] 可以查看批阅结果
- [ ] 可以查看任务列表
- [ ] 可以参与班级讨论

### 教师端
- [ ] 可以创建阅读任务
- [ ] 可以查看学生提交
- [ ] 可以批阅报告（打分+评语）
- [ ] 可以管理学生
- [ ] 可以创建班级讨论
- [ ] 可以查看数据统计

### 管理端
- [ ] 可以管理用户（超管、管理员、教师）
- [ ] 可以查看全局统计
- [ ] 权限控制正确

### 部署
- [ ] 三个端都可以正常访问
- [ ] API路由正确
- [ ] 数据库迁移成功
- [ ] 无报错

---

## 📝 注意事项

1. **数据兼容性** - 现有数据不能丢失
2. **权限控制** - 教师只能看自己班级的数据
3. **用户体验** - 流程要清晰，操作要简单
4. **性能优化** - 列表要分页，查询要优化
5. **错误处理** - 要有友好的错误提示

---

## 🚀 开始实施

Sun确认后，立即开始Phase 1的开发！
