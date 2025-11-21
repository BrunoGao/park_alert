#!/bin/bash

# 香蜜湖公园 AI 监控系统 - 服务状态检查脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGS_DIR="$PROJECT_ROOT/logs"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  香蜜湖公园 AI 监控系统 - 服务状态  ${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查服务状态函数
check_service() {
    local service_name=$1
    local port=$2
    local pid_file="$LOGS_DIR/$service_name.pid"
    local url=$3

    echo -e "${CYAN}$service_name${NC}"
    echo -e "  端口: $port"

    # 检查 PID 文件
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p $pid > /dev/null 2>&1; then
            echo -e "  进程: ${GREEN}运行中 (PID: $pid)${NC}"

            # 检查端口
            if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
                echo -e "  端口: ${GREEN}监听中${NC}"
            else
                echo -e "  端口: ${RED}未监听${NC}"
            fi

            # 检查 HTTP 健康检查
            if [ ! -z "$url" ]; then
                if curl -s --max-time 3 "$url" > /dev/null 2>&1; then
                    echo -e "  健康: ${GREEN}✓ 正常${NC}"
                else
                    echo -e "  健康: ${RED}✗ 异常${NC}"
                fi
            fi
        else
            echo -e "  进程: ${RED}未运行 (PID $pid 不存在)${NC}"
        fi
    else
        echo -e "  进程: ${YELLOW}未运行 (无 PID 文件)${NC}"

        # 检查端口是否被其他进程占用
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            local other_pid=$(lsof -Pi :$port -sTCP:LISTEN -t)
            echo -e "  端口: ${YELLOW}被占用 (PID: $other_pid)${NC}"
        else
            echo -e "  端口: ${YELLOW}未使用${NC}"
        fi
    fi

    echo ""
}

# 检查 PostgreSQL
echo -e "${CYAN}PostgreSQL${NC}"
echo -e "  端口: 5432"
if command -v pg_isready &> /dev/null; then
    if pg_isready -h localhost -p 5432 &> /dev/null; then
        echo -e "  状态: ${GREEN}✓ 运行中${NC}"
    else
        echo -e "  状态: ${RED}✗ 未运行${NC}"
    fi
else
    if lsof -Pi :5432 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "  状态: ${GREEN}✓ 运行中${NC}"
    else
        echo -e "  状态: ${YELLOW}未运行${NC}"
    fi
fi
echo ""

# 检查各个服务
check_service "backend" "8000" "http://localhost:8000/health"
check_service "llm-service" "8001" "http://localhost:8001/health"
check_service "web-dashboard" "5173" "http://localhost:5173"

# 汇总信息
echo -e "${BLUE}========================================${NC}"
echo -e "${YELLOW}服务访问地址:${NC}"
echo -e "  🌐 前端大屏:     ${BLUE}http://localhost:5173${NC}"
echo -e "  🔧 后端 API:     ${BLUE}http://localhost:8000/docs${NC}"
echo -e "  🤖 LLM 服务:     ${BLUE}http://localhost:8001/docs${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查日志目录大小
if [ -d "$LOGS_DIR" ]; then
    LOG_SIZE=$(du -sh "$LOGS_DIR" 2>/dev/null | cut -f1)
    echo -e "${YELLOW}日志目录大小:${NC} $LOG_SIZE ($LOGS_DIR)"
    echo ""
fi
