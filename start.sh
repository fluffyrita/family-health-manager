#!/bin/bash
# 家庭健康管理 - 一键启动脚本
# 局域网内其它设备可通过 http://<本机IP>:8001 访问

set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=================================="
echo "  家庭健康管理系统 启动中..."
echo "=================================="

# 构建前端
echo ""
echo "[1/3] 构建前端..."
cd "$SCRIPT_DIR/frontend"
if [ ! -d "node_modules" ]; then
    echo "  安装前端依赖..."
    npm install
fi
npm run build
echo "  前端构建完成 → frontend/dist/"

# 获取局域网IP
echo ""
echo "[2/3] 检测网络..."
if command -v ipconfig &>/dev/null; then
    LAN_IP=$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo "未知")
else
    LAN_IP=$(hostname -I 2>/dev/null | awk '{print $1}' || echo "未知")
fi

# 启动后端
echo ""
echo "[3/3] 启动服务..."
echo ""
echo "=================================="
echo "  服务已启动!"
echo ""
echo "  本机访问: http://localhost:8001"
echo "  局域网访问: http://${LAN_IP}:8001"
echo ""
echo "  同一WiFi/网络下的其他设备，在浏览器"
echo "  输入上方局域网地址即可使用。"
echo ""
echo "  按 Ctrl+C 停止服务"
echo "=================================="
echo ""

cd "$SCRIPT_DIR/backend"
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8001
