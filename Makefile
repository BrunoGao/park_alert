.PHONY: help docker-up docker-down docker-logs docker-status docker-restart docker-build \
        local-start local-stop local-logs local-status local-restart \
        clean install test portainer

# 默认目标
.DEFAULT_GOAL := help

# 颜色输出
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m # No Color

##@ 帮助

help: ## 显示帮助信息
	@echo "$(BLUE)========================================$(NC)"
	@echo "$(BLUE)  香蜜湖公园 AI 监控系统 - 命令菜单  $(NC)"
	@echo "$(BLUE)========================================$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "用法: $(GREEN)make <目标>$(NC)\n\n"} \
		/^[a-zA-Z_-]+:.*?##/ { printf "  $(BLUE)%-20s$(NC) %s\n", $$1, $$2 } \
		/^##@/ { printf "\n$(YELLOW)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)
	@echo ""

##@ Docker 部署 (推荐生产环境)

docker-up: ## 启动所有服务 (Docker Compose)
	@echo "$(GREEN)启动 Docker 服务...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)✓ 服务启动完成$(NC)"
	@echo ""
	@make docker-status

docker-down: ## 停止所有服务 (Docker Compose)
	@echo "$(YELLOW)停止 Docker 服务...$(NC)"
	docker-compose down
	@echo "$(GREEN)✓ 服务已停止$(NC)"

docker-logs: ## 查看服务日志 (Docker Compose)
	docker-compose logs -f

docker-status: ## 查看服务状态 (Docker Compose)
	@echo "$(BLUE)========================================$(NC)"
	@echo "$(BLUE)  服务状态  $(NC)"
	@echo "$(BLUE)========================================$(NC)"
	@docker-compose ps
	@echo ""
	@echo "$(YELLOW)服务访问地址:$(NC)"
	@echo "  🌐 前端大屏:     $(BLUE)http://localhost:5173$(NC)"
	@echo "  🔧 后端 API:     $(BLUE)http://localhost:8000/docs$(NC)"
	@echo "  🤖 LLM 服务:     $(BLUE)http://localhost:8001/docs$(NC)"
	@echo "  📊 Portainer:    $(BLUE)http://localhost:9000$(NC)"
	@echo ""

docker-restart: ## 重启所有服务 (Docker Compose)
	@echo "$(YELLOW)重启 Docker 服务...$(NC)"
	docker-compose restart
	@echo "$(GREEN)✓ 服务已重启$(NC)"

docker-build: ## 重新构建镜像 (Docker Compose)
	@echo "$(GREEN)构建 Docker 镜像...$(NC)"
	docker-compose build --no-cache
	@echo "$(GREEN)✓ 镜像构建完成$(NC)"

docker-rebuild: docker-down docker-build docker-up ## 完全重建并启动服务

##@ 本地开发 (快速启动)

local-start: ## 启动所有服务 (本地环境)
	@bash scripts/start.sh

local-stop: ## 停止所有服务 (本地环境)
	@bash scripts/stop.sh

local-logs: ## 查看服务日志 (本地环境)
	@bash scripts/logs.sh

local-status: ## 查看服务状态 (本地环境)
	@bash scripts/status.sh

local-restart: local-stop local-start ## 重启所有服务 (本地环境)

##@ 监控工具

portainer: ## 启动 Portainer 监控工具
	@echo "$(GREEN)启动 Portainer...$(NC)"
	docker-compose up -d portainer
	@echo "$(GREEN)✓ Portainer 已启动$(NC)"
	@echo "$(YELLOW)访问地址: $(BLUE)http://localhost:9000$(NC)"
	@echo "$(YELLOW)首次访问需要创建管理员账户$(NC)"

##@ 维护工具

install: ## 安装依赖 (本地开发)
	@echo "$(GREEN)安装后端依赖...$(NC)"
	cd backend && python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt
	@echo "$(GREEN)安装 LLM 服务依赖...$(NC)"
	cd llm-service && python3 -m venv venv && . venv/bin/activate && pip install -r requirements.txt
	@echo "$(GREEN)安装前端依赖...$(NC)"
	cd web-dashboard && npm install
	@echo "$(GREEN)✓ 所有依赖安装完成$(NC)"

test: ## 运行测试
	@echo "$(GREEN)运行后端测试...$(NC)"
	cd backend && . venv/bin/activate && pytest tests/ -v

clean: ## 清理日志和临时文件
	@echo "$(YELLOW)清理日志和临时文件...$(NC)"
	rm -rf logs/*.log
	rm -rf logs/*.pid
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)✓ 清理完成$(NC)"

clean-all: clean ## 清理所有数据（包括 Docker 卷和虚拟环境）
	@echo "$(YELLOW)清理 Docker 数据...$(NC)"
	docker-compose down -v
	@echo "$(YELLOW)清理虚拟环境...$(NC)"
	rm -rf backend/venv
	rm -rf llm-service/venv
	rm -rf edge-ai/venv
	@echo "$(YELLOW)清理 node_modules...$(NC)"
	rm -rf web-dashboard/node_modules
	@echo "$(GREEN)✓ 完全清理完成$(NC)"

##@ 快捷命令

up: docker-up ## 快捷启动 (Docker)
down: docker-down ## 快捷停止 (Docker)
logs: docker-logs ## 快捷查看日志 (Docker)
status: docker-status ## 快捷查看状态 (Docker)
restart: docker-restart ## 快捷重启 (Docker)

start: local-start ## 快捷启动 (本地)
stop: local-stop ## 快捷停止 (本地)
