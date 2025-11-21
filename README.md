# 香蜜湖公园视频 AI 安全&卫生治理系统

一个基于视频AI的园区安全与环境监测系统，支持多种告警类型的实时检测与管理。

## 系统架构

```
park_alert/
├── edge-ai/              # 边缘视频AI服务 (Python + YOLOv8)
├── backend/              # 中央后端服务 (FastAPI)
├── web-dashboard/        # 大屏前端 (Vue3 + Vite)
├── llm-service/          # 大模型解释服务 (FastAPI + Claude)
└── docs/                 # 文档
```

## 功能特性

- ✅ 抽烟告警
- ✅ 跌倒告警
- ✅ 烟雾/火焰告警
- ✅ 垃圾告警
- ✅ 打架斗殴告警（基础检测）

## 🚀 快速开始

### 方式一：Docker 一键启动（推荐）

**最简单的启动方式，适合生产环境和快速演示：**

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 OPENROUTER_API_KEY

# 2. 一键启动所有服务
make docker-up

# 3. 访问服务
# 前端大屏: http://localhost:5173
# 后端 API: http://localhost:8000/docs
# LLM 服务: http://localhost:8001/docs
# Portainer 监控: http://localhost:9000
```

**常用命令：**
```bash
make docker-status  # 查看服务状态
make docker-logs    # 查看日志
make docker-down    # 停止服务
make help           # 查看所有可用命令
```

### 方式二：本地开发环境

**适合开发调试，代码修改实时生效：**

**环境要求：**
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+

**启动步骤：**
```bash
# 1. 安装依赖
make install

# 2. 启动数据库（Docker 方式）
docker run -d --name park_alert_postgres \
  -e POSTGRES_DB=park_alert \
  -e POSTGRES_USER=park_user \
  -e POSTGRES_PASSWORD=park_pass_2024 \
  -p 5432:5432 postgres:14-alpine

# 3. 启动所有服务
make local-start

# 4. 访问服务
# 前端大屏: http://localhost:5173
# 后端 API: http://localhost:8000/docs
# LLM 服务: http://localhost:8001/docs
```

**常用命令：**
```bash
make local-status   # 查看服务状态
make local-logs     # 查看日志
make local-stop     # 停止服务
```

### 服务管理

```bash
# 查看所有可用命令
make help

# 查看服务状态
make status         # Docker 方式
make local-status   # 本地方式

# 查看实时日志
make logs           # Docker 方式
./scripts/logs.sh backend -f  # 本地方式

# 重启服务
make restart        # Docker 方式
make local-restart  # 本地方式

# 清理环境
make clean          # 清理日志
make clean-all      # 完全清理（包括数据）
```

## 📚 文档

- [部署指南](docs/DEPLOYMENT.md) - 详细的部署和启动说明
- [项目总结](docs/PROJECT_SUMMARY.md) - 项目功能和实现细节
- [模块文档](docs/) - 各模块详细文档

## 技术栈

- **边缘AI**: Python, YOLOv8, OpenCV, PyTorch
- **后端**: FastAPI, SQLAlchemy, PostgreSQL
- **前端**: Vue3, Vite, TypeScript, Element Plus
- **AI服务**: Claude API, OpenRouter

## 许可证

专有软件
