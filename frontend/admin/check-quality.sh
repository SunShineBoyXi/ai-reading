#!/bin/bash

echo "=== 前端代码质量检查 ==="
echo ""

cd /Users/rbl/ai-reading/frontend/admin

echo "1. 检查所有 Vue 文件语法..."
ERROR_COUNT=0

for file in $(find src -name "*.vue"); do
    # 检查是否有未闭合的标签
    if ! grep -q "</template>" "$file" 2>/dev/null; then
        if grep -q "<template>" "$file" 2>/dev/null; then
            echo "❌ $file - 缺少 </template>"
            ERROR_COUNT=$((ERROR_COUNT + 1))
        fi
    fi
    
    if ! grep -q "</script>" "$file" 2>/dev/null; then
        if grep -q "<script" "$file" 2>/dev/null; then
            echo "❌ $file - 缺少 </script>"
            ERROR_COUNT=$((ERROR_COUNT + 1))
        fi
    fi
done

if [ $ERROR_COUNT -eq 0 ]; then
    echo "✅ 所有 Vue 文件语法正常"
else
    echo "❌ 发现 $ERROR_COUNT 个语法错误"
fi

echo ""
echo "2. 检查 API 导入..."
for file in $(find src/views -name "*.vue"); do
    if grep -q "from.*api" "$file"; then
        # 检查导入路径是否正确
        if grep -q "from '../api'" "$file" || grep -q "from '../../api'" "$file"; then
            echo "✅ $(basename $file) - API 导入路径正确"
        else
            echo "⚠️  $(basename $file) - API 导入路径可能有问题"
        fi
    fi
done

echo ""
echo "3. 检查路由配置..."
ROUTE_COUNT=$(grep -c "path:" src/router/index.js)
echo "✅ 配置了 $ROUTE_COUNT 个路由"

echo ""
echo "4. 检查组件导入..."
if grep -q "import.*Layout" src/router/index.js; then
    echo "✅ Layout 组件已导入"
fi

echo ""
echo "5. 检查环境配置..."
if [ -f "vite.config.js" ]; then
    echo "✅ vite.config.js 存在"
    PROXY_COUNT=$(grep -c "proxy:" vite.config.js)
    if [ $PROXY_COUNT -gt 0 ]; then
        echo "✅ 代理配置已设置"
    fi
fi

echo ""
echo "6. 检查依赖安装..."
if [ -d "node_modules" ]; then
    echo "✅ node_modules 存在"
    if [ -f "node_modules/vue/package.json" ]; then
        VUE_VERSION=$(grep '"version"' node_modules/vue/package.json | head -1 | cut -d'"' -f4)
        echo "✅ Vue 版本: $VUE_VERSION"
    fi
    if [ -f "node_modules/element-plus/package.json" ]; then
        EP_VERSION=$(grep '"version"' node_modules/element-plus/package.json | head -1 | cut -d'"' -f4)
        echo "✅ Element Plus 版本: $EP_VERSION"
    fi
else
    echo "❌ node_modules 不存在，需要运行 npm install"
fi

echo ""
echo "7. 检查构建产物..."
if [ -d "dist" ]; then
    echo "✅ dist 目录存在"
    DIST_SIZE=$(du -sh dist | cut -f1)
    echo "   构建大小: $DIST_SIZE"
else
    echo "⚠️  dist 目录不存在（未构建）"
fi

echo ""
echo "=== 检查完成 ==="
