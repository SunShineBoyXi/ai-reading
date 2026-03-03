# 📚 AI 阅读管理平台

基于 AI 的中小学阅读管理系统，支持学生阅读记录管理、AI 智能对话、班级讨论、排行榜等功能。

## ✨ 功能特性

**管理端（教师/管理员）**
- 用户管理：多角色权限体系（超管、管理员、教师、家长）
- 学生管理：学生信息 CRUD、批量 Excel 导入
- 阅读记录：阅读报告管理、评分、批阅标记
- 班级讨论：普通讨论 / 辩论 / 故事模式，支持访问码和置顶
- 数据统计：阅读排行榜、使用量排行、年级统计、书籍评分
- 文件管理：文件上传下载（PDF/Word/Excel/TXT）

**学生端**
- 学号 + 姓名登录
- AI 智能对话（接入 DeepSeek 大模型，SSE 流式输出）
- 参与班级讨论
- 查看个人阅读记录和聊天历史

## 🛠 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.9+ / FastAPI / SQLAlchemy / Pydantic |
| 管理端前端 | Vue 3 / Element Plus / Vite / Pinia / Vue Router |
| 学生端前端 | Vue 3 / Element Plus / Vite / Pinia / Vue Router |
| 数据库 | SQLite（开发）/ MySQL（生产） |
| AI 接口 | DeepSeek API（兼容 OpenAI 格式） |
| 认证 | JWT（Bearer Token） |

## 📁 项目结构

```
ai-reading/
├── backend/                    # 后端服务
│   ├── main.py                 # FastAPI 入口
│   ├── .env                    # 环境变量配置
│   ├── app/
│   │   ├── api/                # 路由层
│   │   │   ├── user.py         # 用户管理
│   │   │   ├── student.py      # 学生管理
│   │   │   ├── reading.py      # 阅读记录
│   │   │   ├── discussion.py   # 班级讨论
│   │   │   ├── ai_chat.py      # AI 对话
│   │   │   ├── files.py        # 文件管理
│   │   │   ├── ranking.py      # 排行榜 & 统计
│   │   │   └── bulk_import.py  # 批量导入
│   │   ├── core/               # 核心模块
│   │   │   ├── config.py       # 配置管理
│   │   │   ├── database.py     # 数据库连接
│   │   │   └── security.py     # 认证 & 鉴权
│   │   ├── models/             # 数据模型
│   │   │   ├── user.py         # SysUser / TeacherClass
│   │   │   ├── student.py      # Student / ReadingRecord / StudentChat
│   │   │   └── discussion.py   # ClassDiscussion / DiscussionMessage
│   │   └── schemas/            # Pydantic 模型
│   │       └── schemas.py
│   └── uploads/                # 上传文件目录
├── frontend/
│   ├── admin/                  # 管理端前端（端口 3001）
│   │   └── src/
│   │       ├── views/          # 页面组件
│   │       ├── api/            # API 封装
│   │       ├── router/         # 路由配置
│   │       └── store/          # 状态管理
│   └── student/                # 学生端前端（端口 3002）
│       └── src/
│           ├── views/          # 页面组件
│           ├── api/            # API 封装
│           ├── router/         # 路由配置
│           └── store/          # 状态管理
├── start.sh                    # 启动脚本
└── docs/                       # 项目文档
    ├── API.md                  # API 接口文档
    └── DEPLOY.md               # 部署文档
```

## 🚀 快速开始

### 环境要求

- Python 3.9+
- Node.js 18+
- npm 或 yarn

### 1. 克隆项目

```bash
git clone <repo-url>
cd ai-reading
```

### 2. 启动后端

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install fastapi uvicorn sqlalchemy pydantic python-dotenv \
            python-jose bcrypt aiohttp python-multipart openpyxl
```

配置环境变量（编辑 `backend/.env`）：

```env
AI_API_KEY=your-api-key
AI_API_BASE=https://api.deepseek.com/v1
AI_MODEL=deepseek-chat
DB_TYPE=sqlite
SECRET_KEY=your-secret-key
```

启动服务：

```bash
uvicorn main:app --reload --port 8000
```

### 3. 启动管理端前端

```bash
cd frontend/admin
npm install
npm run dev
```

### 4. 启动学生端前端

```bash
cd frontend/student
npm install
npm run dev
```

### 5. 一键启动（可选）

```bash
chmod +x start.sh
./start.sh
```

启动脚本会自动创建超级管理员账号并提示分别启动三个服务。

## 🔗 访问地址

| 服务 | 地址 |
|------|------|
| 后端 API | http://localhost:8000 |
| Swagger 文档 | http://localhost:8000/docs |
| 管理端 | http://localhost:3001 |
| 学生端 | http://localhost:3002 |

## 👤 默认账号

| 角色 | 账号 | 密码 |
|------|------|------|
| 超级管理员 | admin | admin123 |

> 首次运行 `start.sh` 会自动创建超级管理员。也可手动在 Swagger 文档中调用注册接口创建其他用户。

## 📖 文档

- [API 接口文档](docs/API.md)
- [部署文档](docs/DEPLOY.md)

## 📄 License

MIT
