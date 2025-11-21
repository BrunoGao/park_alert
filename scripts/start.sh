#!/bin/bash

# 香蜜湖公园 AI 监控系统 - 启动脚本
# 用于本地开发环境快速启动所有服务

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  香蜜湖公园 AI 监控系统 - 启动服务  ${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查依赖
echo -e "${YELLOW}[1/6] 检查依赖...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}错误: 未安装 Python 3${NC}"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo -e "${RED}错误: 未安装 Node.js${NC}"
    exit 1
fi

if ! command -v npm &> /dev/null; then
    echo -e "${RED}错误: 未安装 npm${NC}"
    exit 1
fi

echo -e "${GREEN}✓ 依赖检查完成${NC}"
echo ""

# 创建日志目录
LOGS_DIR="$PROJECT_ROOT/logs"
mkdir -p "$LOGS_DIR"

# 启动 PostgreSQL (如果本地有的话)
echo -e "${YELLOW}[2/6] 检查 PostgreSQL...${NC}"
if command -v pg_isready &> /dev/null; then
    if pg_isready -h localhost -p 5432 &> /dev/null; then
        echo -e "${GREEN}✓ PostgreSQL 已运行${NC}"
    else
        echo -e "${YELLOW}⚠ PostgreSQL 未运行，请手动启动或使用 Docker${NC}"
    fi
else
    echo -e "${YELLOW}⚠ 未检测到 PostgreSQL，请确保数据库已运行${NC}"
fi
echo ""

# 启动后端服务
echo -e "${YELLOW}[3/6] 启动后端服务 (端口 8000)...${NC}"
cd "$PROJECT_ROOT/backend"
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -q -r requirements.txt
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > "$LOGS_DIR/backend.log" 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > "$LOGS_DIR/backend.pid"
echo -e "${GREEN}✓ 后端服务已启动 (PID: $BACKEND_PID)${NC}"
echo -e "  日志: $LOGS_DIR/backend.log"
echo ""

# 等待后端就绪
echo -e "${YELLOW}等待后端服务就绪...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ 后端服务就绪${NC}"
        break
    fi
    sleep 1
done
echo ""

# 启动 LLM 服务
echo -e "${YELLOW}[4/6] 启动 LLM 服务 (端口 8001)...${NC}"
cd "$PROJECT_ROOT/llm-service"
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -q -r requirements.txt
nohup uvicorn app.main:app --host 0.0.0.0 --port 8001 > "$LOGS_DIR/llm-service.log" 2>&1 &
LLM_PID=$!
echo $LLM_PID > "$LOGS_DIR/llm-service.pid"
echo -e "${GREEN}✓ LLM 服务已启动 (PID: $LLM_PID)${NC}"
echo -e "  日志: $LOGS_DIR/llm-service.log"
echo ""

# 启动前端服务
echo -e "${YELLOW}[5/6] 启动前端服务 (端口 5173)...${NC}"
cd "$PROJECT_ROOT/web-dashboard"
if [ ! -d "node_modules" ]; then
    echo "安装依赖..."
    npm install
fi
nohup npm run dev -- --host 0.0.0.0 > "$LOGS_DIR/web-dashboard.log" 2>&1 &
WEB_PID=$!
echo $WEB_PID > "$LOGS_DIR/web-dashboard.pid"
echo -e "${GREEN}✓ 前端服务已启动 (PID: $WEB_PID)${NC}"
echo -e "  日志: $LOGS_DIR/web-dashboard.log"
echo ""

# 显示服务信息
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}✓ 所有服务启动完成！${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}服务访问地址:${NC}"
echo -e "  🌐 前端大屏:     ${BLUE}http://localhost:5173${NC}"
echo -e "  🔧 后端 API:     ${BLUE}http://localhost:8000/docs${NC}"
echo -e "  🤖 LLM 服务:     ${BLUE}http://localhost:8001/docs${NC}"
echo ""
echo -e "${YELLOW}管理命令:${NC}"
echo -e "  查看日志:     ${BLUE}./scripts/logs.sh${NC}"
echo -e "  查看状态:     ${BLUE}./scripts/status.sh${NC}"
echo -e "  停止服务:     ${BLUE}./scripts/stop.sh${NC}"
echo ""
echo -e "${YELLOW}提示:${NC} 首次启动可能需要几秒钟等待服务完全就绪"
echo ""
