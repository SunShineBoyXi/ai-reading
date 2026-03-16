#!/bin/bash

echo "=== AI 阅读管理后台 - 登录测试 ==="
echo ""

# 测试后端是否运行
echo "1. 检查后端服务..."
if curl -s http://localhost:8080/docs > /dev/null; then
    echo "✅ 后端服务正常运行"
else
    echo "❌ 后端服务未运行，请先启动后端"
    exit 1
fi

echo ""
echo "2. 测试登录接口..."

# 测试管理员登录
echo "测试账号: admin"
RESPONSE=$(curl -s -X POST http://localhost:8080/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}')

if echo "$RESPONSE" | grep -q "access_token"; then
    echo "✅ 登录成功"
    echo "响应: $RESPONSE"
    
    # 提取 token
    TOKEN=$(echo "$RESPONSE" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    echo ""
    echo "Token: ${TOKEN:0:50}..."
    
    # 测试带 token 的请求
    echo ""
    echo "3. 测试认证请求..."
    AUTH_TEST=$(curl -s http://localhost:8080/user/search \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"page":1,"page_size":10}')
    
    if echo "$AUTH_TEST" | grep -q "items"; then
        echo "✅ 认证请求成功"
    else
        echo "❌ 认证请求失败"
        echo "响应: $AUTH_TEST"
    fi
else
    echo "❌ 登录失败"
    echo "响应: $RESPONSE"
fi

echo ""
echo "=== 测试完成 ==="
echo ""
echo "前端修复内容："
echo "✅ 路由守卫逻辑重构"
echo "✅ 登录跳转修复"
echo "✅ 路由配置补全（10个页面）"
echo "✅ 侧边栏菜单补全"
echo "✅ 401 跳转路径修复"
echo ""
echo "启动前端开发服务器："
echo "  cd /Users/rbl/ai-reading/frontend/admin"
echo "  npm run dev"
echo ""
echo "访问地址: http://localhost:3001/admin/"
echo "测试账号: admin / admin123"
