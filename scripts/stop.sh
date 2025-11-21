#!/bin/bash

# 香蜜湖公园 AI 监控系统 - 停止脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGS_DIR="$PROJECT_ROOT/logs"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  香蜜湖公园 AI 监控系统 - 停止服务  ${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 停止服务函数
stop_service() {
    local service_name=$1
    local pid_file="$LOGS_DIR/$service_name.pid"

    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if ps -p $pid > /dev/null 2>&1; then
            echo -e "${YELLOW}停止 $service_name (PID: $pid)...${NC}"
            kill $pid
            sleep 2
            if ps -p $pid > /dev/null 2>&1; then
                echo -e "${RED}强制停止 $service_name...${NC}"
                kill -9 $pid
            fi
            echo -e "${GREEN}✓ $service_name 已停止${NC}"
        else
            echo -e "${YELLOW}⚠ $service_name 未运行 (PID: $pid 不存在)${NC}"
        fi
        rm "$pid_file"
    else
        echo -e "${YELLOW}⚠ 未找到 $service_name 的 PID 文件${NC}"
    fi
}

# 停止所有服务
echo -e "${YELLOW}[1/3] 停止前端服务...${NC}"
stop_service "web-dashboard"
echo ""

echo -e "${YELLOW}[2/3] 停止 LLM 服务...${NC}"
stop_service "llm-service"
echo ""

echo -e "${YELLOW}[3/3] 停止后端服务...${NC}"
stop_service "backend"
echo ""

# 额外清理：查找并停止可能残留的进程
echo -e "${YELLOW}清理残留进程...${NC}"

# 停止可能残留的 uvicorn 进程
pkill -f "uvicorn app.main:app" 2>/dev/null || true

# 停止可能残留的 vite 进程
pkill -f "vite" 2>/dev/null || true

echo -e "${GREEN}✓ 清理完成${NC}"
echo ""

echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}✓ 所有服务已停止！${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
