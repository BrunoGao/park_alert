#!/bin/bash

# 香蜜湖公园 AI 监控系统 - 日志查看脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGS_DIR="$PROJECT_ROOT/logs"

# 显示帮助信息
show_help() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  香蜜湖公园 AI 监控系统 - 日志查看  ${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
    echo "用法: $0 [服务名] [选项]"
    echo ""
    echo "服务名:"
    echo "  backend       - 后端服务日志"
    echo "  llm           - LLM 服务日志"
    echo "  web           - 前端服务日志"
    echo "  all (默认)    - 所有服务日志"
    echo ""
    echo "选项:"
    echo "  -f, --follow  - 实时跟踪日志 (类似 tail -f)"
    echo "  -n N          - 显示最后 N 行 (默认 50)"
    echo "  -h, --help    - 显示此帮助信息"
    echo ""
    echo "示例:"
    echo "  $0                    # 查看所有日志的最后 50 行"
    echo "  $0 backend -f         # 实时跟踪后端日志"
    echo "  $0 llm -n 100         # 查看 LLM 服务最后 100 行日志"
    echo ""
}

# 检查日志目录
if [ ! -d "$LOGS_DIR" ]; then
    echo -e "${RED}错误: 日志目录不存在: $LOGS_DIR${NC}"
    echo -e "${YELLOW}提示: 请先启动服务 (./scripts/start.sh)${NC}"
    exit 1
fi

# 解析参数
SERVICE="all"
FOLLOW=false
LINES=50

while [[ $# -gt 0 ]]; do
    case $1 in
        backend|llm|web|all)
            SERVICE=$1
            shift
            ;;
        -f|--follow)
            FOLLOW=true
            shift
            ;;
        -n)
            LINES=$2
            shift 2
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            echo -e "${RED}错误: 未知参数 $1${NC}"
            show_help
            exit 1
            ;;
    esac
done

# 显示日志函数
show_log() {
    local service=$1
    local log_file=""

    case $service in
        backend)
            log_file="$LOGS_DIR/backend.log"
            ;;
        llm)
            log_file="$LOGS_DIR/llm-service.log"
            ;;
        web)
            log_file="$LOGS_DIR/web-dashboard.log"
            ;;
    esac

    if [ ! -f "$log_file" ]; then
        echo -e "${RED}错误: 日志文件不存在: $log_file${NC}"
        return 1
    fi

    echo -e "${BLUE}========== $service 日志 ==========${NC}"

    if [ "$FOLLOW" = true ]; then
        tail -f "$log_file"
    else
        tail -n "$LINES" "$log_file"
    fi

    echo ""
}

# 显示日志
if [ "$SERVICE" = "all" ]; then
    if [ "$FOLLOW" = true ]; then
        echo -e "${YELLOW}注意: 无法同时实时跟踪多个日志文件${NC}"
        echo -e "${YELLOW}请指定具体服务，例如: $0 backend -f${NC}"
        echo ""
        show_log "backend"
        show_log "llm"
        show_log "web"
    else
        show_log "backend"
        echo ""
        show_log "llm"
        echo ""
        show_log "web"
    fi
else
    show_log "$SERVICE"
fi
