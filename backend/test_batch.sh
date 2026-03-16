#!/bin/bash
# 快速测试批量操作接口

echo "==================================="
echo "Phase 4 批量操作接口测试"
echo "==================================="

cd /Users/rbl/ai-reading/backend
source /Users/rbl/miniconda3/bin/activate ai-reading

# 检查服务是否运行
echo ""
echo "检查后端服务状态..."
if curl -s http://localhost:8080/health > /dev/null 2>&1; then
    echo "✓ 后端服务正在运行"
else
    echo "✗ 后端服务未运行"
    echo ""
    echo "请先启动后端服务："
    echo "  cd /Users/rbl/ai-reading/backend"
    echo "  ./start.sh"
    exit 1
fi

# 运行测试脚本
echo ""
echo "开始测试批量操作接口..."
echo ""
python3 test_batch_operations.py

echo ""
echo "==================================="
echo "测试完成"
echo "==================================="
