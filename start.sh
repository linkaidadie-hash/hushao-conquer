#!/bin/bash

echo "========================================"
echo "  沪少征服录 - 启动脚本"
echo "========================================"
echo ""

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

# 检查Node
if ! command -v node &> /dev/null; then
    echo "[错误] 未找到Node.js，请先安装Node.js 14+"
    exit 1
fi

echo "[1/3] 安装后端依赖..."
cd "$(dirname "$0")/backend"
pip install -r requirements.txt -q

echo "[2/3] 安装前端依赖..."
cd "$(dirname "$0")/frontend"
npm install

echo "[3/3] 启动服务..."
echo ""

# 启动后端
cd "$(dirname "$0")/backend"
python3 main.py &
BACKEND_PID=$!

# 等待后端启动
echo "等待后端启动..."
sleep 3

# 启动前端
cd "$(dirname "$0")/frontend"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo "  服务已启动！"
echo "  后端: http://localhost:8000"
echo "  前端: http://localhost:3000"
echo "========================================"
echo ""
echo "按 Ctrl+C 停止服务"

# 等待中断
wait