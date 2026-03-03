#!/bin/bash

# AI 阅读管理平台 - 快速启动脚本

echo "🚀 启动 AI 阅读管理平台..."

# 检查是否在项目根目录
if [ ! -f "README.md" ]; then
    echo "❌ 请在项目根目录运行此脚本"
    exit 1
fi

# 启动后端
echo "📦 启动后端服务..."
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!
echo "✅ 后端服务已启动 (PID: $BACKEND_PID, Port: 8000)"
cd ..

# 等待后端启动
sleep 3

# 启动管理后台
echo "🎨 启动管理后台..."
cd frontend/admin
npm run dev &
ADMIN_PID=$!
echo "✅ 管理后台已启动 (PID: $ADMIN_PID)"
cd ../..

# 启动教师端
echo "👨‍🏫 启动教师端..."
cd frontend/teacher
npm run dev &
TEACHER_PID=$!
echo "✅ 教师端已启动 (PID: $TEACHER_PID)"
cd ../..

echo ""
echo "🎉 所有服务已启动！"
echo ""
echo "📍 访问地址："
echo "   - 后端 API: http://localhost:8000"
echo "   - API 文档: http://localhost:8000/docs"
echo "   - 管理后台: http://localhost:5173/admin/"
echo "   - 教师端: http://localhost:5174/teacher/"
echo ""
echo "💡 提示："
echo "   - 按 Ctrl+C 停止所有服务"
echo "   - 查看日志: tail -f backend/logs/*.log"
echo ""

# 保存 PID 到文件
echo "$BACKEND_PID" > .pids
echo "$ADMIN_PID" >> .pids
echo "$TEACHER_PID" >> .pids

# 等待用户中断
trap "echo ''; echo '🛑 正在停止所有服务...'; kill $BACKEND_PID $ADMIN_PID $TEACHER_PID 2>/dev/null; rm -f .pids; echo '✅ 所有服务已停止'; exit 0" INT

wait
