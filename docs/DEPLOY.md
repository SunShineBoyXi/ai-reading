# 🚀 部署文档

## 1. 本地开发环境搭建

### 1.1 环境要求

| 依赖 | 版本 |
|------|------|
| Python | 3.9+ |
| Node.js | 18+ |
| npm | 9+ |

### 1.2 后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 安装依赖
pip install fastapi uvicorn[standard] sqlalchemy pydantic pydantic-settings \
            python-dotenv python-jose[cryptography] bcrypt aiohttp \
            python-multipart openpyxl pymysql

# 配置环境变量
cp .env.example .env              # 或直接编辑 .env

# 启动（开发模式，热重载）
uvicorn main:app --reload --port 8000
```

启动后访问：
- API：http://localhost:8000
- Swagger 文档：http://localhost:8000/docs
- ReDoc 文档：http://localhost:8000/redoc

### 1.3 管理端前端

```bash
cd frontend/admin
npm install
npm run dev
```

访问：http://localhost:3001

### 1.4 学生端前端

```bash
cd frontend/student
npm install
npm run dev
```

访问：http://localhost:3002

### 1.5 初始化管理员

首次运行可执行启动脚本自动创建超级管理员：

```bash
chmod +x start.sh
./start.sh
```

或手动创建：

```bash
cd backend
source venv/bin/activate
python -c "
from app.core.database import SessionLocal, engine, Base
from app.models import *
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()
if not db.query(SysUser).filter(SysUser.username == 'admin').first():
    admin = SysUser(username='admin', password=hash_password('admin123'), name='超级管理员', role=0)
    db.add(admin)
    db.commit()
    print('已创建超级管理员: admin / admin123')
db.close()
"
```

---

## 2. 环境变量说明

所有环境变量在 `backend/.env` 中配置：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `DB_TYPE` | `sqlite` | 数据库类型：`sqlite` 或 `mysql` |
| `DB_HOST` | `localhost` | MySQL 主机地址 |
| `DB_PORT` | `3306` | MySQL 端口 |
| `DB_USER` | `root` | MySQL 用户名 |
| `DB_PASS` | `123456` | MySQL 密码 |
| `DB_NAME` | `ai_reading` | MySQL 数据库名 |
| `REDIS_HOST` | `localhost` | Redis 主机（预留） |
| `REDIS_PORT` | `6379` | Redis 端口（预留） |
| `SECRET_KEY` | `ai-reading-secret-key-...` | JWT 签名密钥，**生产环境务必修改** |
| `AI_API_KEY` | （空） | DeepSeek API Key |
| `AI_API_BASE` | `https://api.deepseek.com/v1` | AI API 基础地址 |
| `AI_MODEL` | `deepseek-chat` | AI 模型名称 |
| `UPLOAD_DIR` | `uploads` | 文件上传目录 |

---

## 3. 数据库切换（SQLite → MySQL）

### 3.1 创建 MySQL 数据库

```sql
CREATE DATABASE ai_reading CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3.2 修改环境变量

编辑 `backend/.env`：

```env
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASS=your_password
DB_NAME=ai_reading
```

### 3.3 安装 MySQL 驱动

```bash
pip install pymysql
```

### 3.4 启动服务

```bash
uvicorn main:app --reload --port 8000
```

首次启动会自动通过 SQLAlchemy 的 `create_all` 创建所有表。

> SQLite 数据库文件位于 `backend/ai_reading.db`，切换到 MySQL 后数据不会自动迁移。如需迁移历史数据，请手动导出导入。

---

## 4. 生产环境部署（Docker Compose）

### 4.1 项目根目录创建 Dockerfile

**`backend/Dockerfile`**：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir \
    fastapi uvicorn[standard] sqlalchemy pydantic pydantic-settings \
    python-dotenv python-jose[cryptography] bcrypt aiohttp \
    python-multipart openpyxl pymysql

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**`frontend/admin/Dockerfile`**：

```dockerfile
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 3001
```

**`frontend/student/Dockerfile`**：

```dockerfile
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 3002
```

### 4.2 Nginx 配置

管理端 `frontend/admin/nginx.conf`：

```nginx
server {
    listen 3001;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /user/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /srms/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

学生端 `frontend/student/nginx.conf`：

```nginx
server {
    listen 3002;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /srms/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4.3 Docker Compose

在项目根目录创建 `docker-compose.yml`：

```yaml
version: "3.8"

services:
  mysql:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: ai_reading_pass
      MYSQL_DATABASE: ai_reading
      MYSQL_CHARSET: utf8mb4
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
    command: --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DB_TYPE: mysql
      DB_HOST: mysql
      DB_PORT: 3306
      DB_USER: root
      DB_PASS: ai_reading_pass
      DB_NAME: ai_reading
      SECRET_KEY: change-this-to-a-random-string
      AI_API_KEY: ${AI_API_KEY:-}
      AI_API_BASE: ${AI_API_BASE:-https://api.deepseek.com/v1}
      AI_MODEL: ${AI_MODEL:-deepseek-chat}
    depends_on:
      mysql:
        condition: service_healthy
    volumes:
      - uploads:/app/uploads

  admin:
    build: ./frontend/admin
    ports:
      - "3001:3001"
    depends_on:
      - backend

  student:
    build: ./frontend/student
    ports:
      - "3002:3002"
    depends_on:
      - backend

volumes:
  mysql_data:
  uploads:
```

### 4.4 启动

```bash
# 构建并启动所有服务
docker compose up -d --build

# 查看日志
docker compose logs -f

# 停止
docker compose down

# 停止并清除数据
docker compose down -v
```

### 4.5 初始化管理员（Docker 环境）

```bash
docker compose exec backend python -c "
from app.core.database import SessionLocal, engine, Base
from app.models import *
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()
if not db.query(SysUser).filter(SysUser.username == 'admin').first():
    admin = SysUser(username='admin', password=hash_password('admin123'), name='超级管理员', role=0)
    db.add(admin)
    db.commit()
    print('已创建超级管理员: admin / admin123')
db.close()
"
```

---

## 5. 生产环境注意事项

### 5.1 安全配置

- **务必修改** `SECRET_KEY` 为随机字符串（可用 `openssl rand -hex 32` 生成）
- **务必修改** MySQL 密码
- 生产环境关闭 CORS `allow_origins=["*"]`，改为具体域名
- 配置 HTTPS（推荐使用 Nginx 反向代理 + Let's Encrypt）

### 5.2 性能优化

- 后端使用 Gunicorn + Uvicorn workers：
  ```bash
  gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
  ```
- 前端开启 gzip 压缩
- MySQL 配置连接池（已在代码中配置 `pool_pre_ping` 和 `pool_recycle`）

### 5.3 数据备份

SQLite 备份：
```bash
cp backend/ai_reading.db backend/ai_reading.db.bak
```

MySQL 备份：
```bash
docker compose exec mysql mysqldump -u root -pai_reading_pass ai_reading > backup.sql
```
