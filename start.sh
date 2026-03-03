#!/bin/bash
# AI Reading Platform - 启动脚本
# 后端: http://localhost:8000 (API + Swagger文档: /docs)
# 管理端: http://localhost:3001
# 学生端: http://localhost:3002

DIR="$(cd "$(dirname "$0")" && pwd)"

echo "🚀 启动 AI 阅读管理平台..."

# 创建超级管理员（首次运行）
cd "$DIR/backend"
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
    print('✅ 已创建超级管理员: admin / admin123')
else:
    print('ℹ️  超级管理员已存在')
db.close()
" 2>&1

echo ""
echo "📋 启动服务..."
echo "  后端 API:  http://localhost:8000"
echo "  API 文档:  http://localhost:8000/docs"
echo "  管理端:    http://localhost:3001"
echo "  学生端:    http://localhost:3002"
echo ""
echo "  管理员账号: admin / admin123"
echo ""
echo "请在三个终端分别运行:"
echo "  1) cd $DIR/backend && source venv/bin/activate && uvicorn main:app --reload --port 8000"
echo "  2) cd $DIR/frontend/admin && npm run dev"
echo "  3) cd $DIR/frontend/student && npm run dev"
echo ""
echo "或者使用 Ctrl+C 退出后手动启动"
