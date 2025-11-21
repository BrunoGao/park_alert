# 香蜜湖公园 AI 监控系统 - 部署指南

本文档提供两种部署方式：**Docker Compose（推荐）** 和 **本地开发环境**。

---

## 🚀 快速开始

### 方式一：Docker Compose 部署（推荐）

**优点**：
- ✅ 一键启动所有服务
- ✅ 自动处理依赖（PostgreSQL、Python、Node.js）
- ✅ 环境隔离，不污染本机
- ✅ 生产级配置
- ✅ 集成 Portainer 监控工具

**前置要求**：
- Docker 20.10+
- Docker Compose 2.0+

**启动步骤**：

```bash
# 1. 克隆项目（如果还没有）
git clone <repository-url>
cd park_alert

# 2. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 OPENROUTER_API_KEY

# 3. 一键启动所有服务
make docker-up

# 或者使用 docker-compose 命令
docker-compose up -d
```

**访问服务**：
- 🌐 **前端大屏**: http://localhost:5173
- 🔧 **后端 API**: http://localhost:8000/docs
- 🤖 **LLM 服务**: http://localhost:8001/docs
- 📊 **Portainer 监控**: http://localhost:9000

**常用命令**：

```bash
# 查看服务状态
make docker-status

# 查看日志
make docker-logs

# 停止服务
make docker-down

# 重启服务
make docker-restart

# 重新构建镜像
make docker-build
```

---

### 方式二：本地开发环境

**优点**：
- ✅ 快速启动，适合开发调试
- ✅ 代码修改即时生效
- ✅ 可以使用 IDE 调试

**前置要求**：
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ (本地或 Docker)

**启动步骤**：

```bash
# 1. 安装依赖
make install

# 2. 配置数据库
# 方式 A: 使用 Docker PostgreSQL
docker run -d \
  --name park_alert_postgres \
  -e POSTGRES_DB=park_alert \
  -e POSTGRES_USER=park_user \
  -e POSTGRES_PASSWORD=park_pass_2024 \
  -p 5432:5432 \
  postgres:14-alpine

# 方式 B: 使用本地 PostgreSQL
# 创建数据库: park_alert
# 配置连接信息到各服务的 .env 文件

# 3. 启动所有服务
make local-start

# 或手动启动各服务
./scripts/start.sh
```

**常用命令**：

```bash
# 查看服务状态
make local-status

# 查看日志
make local-logs

# 停止服务
make local-stop

# 重启服务
make local-restart
```

---

## 📋 完整命令列表

查看所有可用命令：

```bash
make help
```

输出示例：

```
========================================
  香蜜湖公园 AI 监控系统 - 命令菜单
========================================

用法: make <目标>

Docker 部署 (推荐生产环境)
  docker-up            启动所有服务 (Docker Compose)
  docker-down          停止所有服务 (Docker Compose)
  docker-logs          查看服务日志 (Docker Compose)
  docker-status        查看服务状态 (Docker Compose)
  docker-restart       重启所有服务 (Docker Compose)
  docker-build         重新构建镜像 (Docker Compose)
  docker-rebuild       完全重建并启动服务

本地开发 (快速启动)
  local-start          启动所有服务 (本地环境)
  local-stop           停止所有服务 (本地环境)
  local-logs           查看服务日志 (本地环境)
  local-status         查看服务状态 (本地环境)
  local-restart        重启所有服务 (本地环境)

监控工具
  portainer            启动 Portainer 监控工具

维护工具
  install              安装依赖 (本地开发)
  test                 运行测试
  clean                清理日志和临时文件
  clean-all            清理所有数据（包括 Docker 卷和虚拟环境）

快捷命令
  up                   快捷启动 (Docker)
  down                 快捷停止 (Docker)
  logs                 快捷查看日志 (Docker)
  status               快捷查看状态 (Docker)
  restart              快捷重启 (Docker)
  start                快捷启动 (本地)
  stop                 快捷停止 (本地)
```

---

## 🔧 服务管理

### 查看服务状态

**Docker 方式**：
```bash
make docker-status
# 或
docker-compose ps
```

**本地方式**：
```bash
make local-status
# 或
./scripts/status.sh
```

### 查看日志

**Docker 方式**：
```bash
# 查看所有服务日志
make docker-logs

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f llm-service
docker-compose logs -f web-dashboard
```

**本地方式**：
```bash
# 查看所有日志
./scripts/logs.sh

# 查看特定服务日志
./scripts/logs.sh backend
./scripts/logs.sh llm

# 实时跟踪日志
./scripts/logs.sh backend -f

# 查看最后 100 行
./scripts/logs.sh backend -n 100
```

### 重启服务

**Docker 方式**：
```bash
# 重启所有服务
make docker-restart

# 重启特定服务
docker-compose restart backend
```

**本地方式**：
```bash
# 重启所有服务
make local-restart

# 重启特定服务（需要手动操作）
make local-stop
# 修改代码或配置
make local-start
```

---

## 📊 监控和管理

### Portainer 容器管理

Portainer 是一个强大的 Docker 容器管理 UI，已集成到项目中。

**启动 Portainer**：
```bash
make portainer
```

**访问**: http://localhost:9000

**首次使用**：
1. 访问 http://localhost:9000
2. 创建管理员账户（用户名/密码）
3. 选择 "Local" 环境
4. 即可查看所有容器、镜像、网络、卷等

**功能**：
- 📈 实时监控容器状态
- 📋 查看容器日志
- 🔧 启动/停止/重启容器
- 💻 进入容器终端
- 📊 资源使用统计

---

## 🛠️ 配置说明

### 环境变量

**项目根目录 `.env`**（用于 Docker Compose）：
```env
# OpenRouter API Key
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxx

# Database
POSTGRES_DB=park_alert
POSTGRES_USER=park_user
POSTGRES_PASSWORD=park_pass_2024

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**后端 `backend/.env`**：
```env
DATABASE_URL=postgresql://park_user:park_pass_2024@localhost:5432/park_alert
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

**LLM 服务 `llm-service/.env`**：
```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxx
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
BACKEND_API_URL=http://localhost:8000
API_PORT=8001
```

**前端 `web-dashboard/.env`**：
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_LLM_API_URL=http://localhost:8001
```

---

## 🧪 测试

### 运行测试

```bash
# 运行后端测试
make test

# 或手动运行
cd backend
source venv/bin/activate
pytest tests/ -v
```

### 手动测试

```bash
# 启动服务后，运行手动测试脚本
cd backend
python tests/manual_test.py
```

---

## 🐛 故障排查

### 端口被占用

**问题**：服务启动失败，提示端口被占用

**解决**：
```bash
# 查看端口占用
lsof -i :8000
lsof -i :8001
lsof -i :5173

# 停止占用端口的进程
kill -9 <PID>
```

### 数据库连接失败

**问题**：后端启动失败，无法连接数据库

**解决**：
1. 确保 PostgreSQL 正在运行
2. 检查数据库连接字符串
3. 验证数据库账户权限

```bash
# 测试数据库连接
psql -h localhost -U park_user -d park_alert
```

### Docker 镜像构建失败

**问题**：docker-compose build 失败

**解决**：
```bash
# 清理 Docker 缓存
docker system prune -a

# 重新构建（不使用缓存）
make docker-build
```

### 服务启动但无法访问

**问题**：服务显示运行中，但浏览器无法访问

**解决**：
1. 检查防火墙设置
2. 查看服务日志
3. 验证健康检查状态

```bash
# 查看服务健康状态
curl http://localhost:8000/health
curl http://localhost:8001/health

# 查看详细日志
make docker-logs
# 或
make local-logs
```

---

## 📦 生产部署建议

### 使用 Docker Compose（推荐）

1. **使用环境变量文件**：
   ```bash
   cp .env.example .env
   # 修改 .env 设置生产环境配置
   ```

2. **配置反向代理（Nginx）**：
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       # 前端
       location / {
           proxy_pass http://localhost:5173;
           proxy_set_header Host $host;
       }

       # 后端 API
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
       }

       # LLM 服务
       location /llm {
           proxy_pass http://localhost:8001;
           proxy_set_header Host $host;
       }
   }
   ```

3. **使用 HTTPS**：
   ```bash
   # 使用 Let's Encrypt
   certbot --nginx -d your-domain.com
   ```

4. **设置开机自启动**：
   ```bash
   # 创建 systemd 服务
   sudo nano /etc/systemd/system/park-alert.service
   ```

   ```ini
   [Unit]
   Description=Park Alert System
   After=docker.service
   Requires=docker.service

   [Service]
   Type=oneshot
   RemainAfterExit=yes
   WorkingDirectory=/path/to/park_alert
   ExecStart=/usr/local/bin/docker-compose up -d
   ExecStop=/usr/local/bin/docker-compose down

   [Install]
   WantedBy=multi-user.target
   ```

   ```bash
   sudo systemctl enable park-alert
   sudo systemctl start park-alert
   ```

5. **定期备份**：
   ```bash
   # 备份数据库
   docker exec park_alert_postgres pg_dump -U park_user park_alert > backup.sql

   # 备份 Docker 卷
   docker run --rm -v park_alert_postgres_data:/data -v $(pwd):/backup \
     alpine tar czf /backup/postgres_data.tar.gz /data
   ```

---

## 🔄 更新和升级

### 更新代码

```bash
# 拉取最新代码
git pull origin master

# Docker 方式
make docker-rebuild

# 本地方式
make local-stop
make install
make local-start
```

### 数据库迁移

```bash
# 进入后端目录
cd backend

# 创建迁移
alembic revision --autogenerate -m "描述"

# 执行迁移
alembic upgrade head
```

---

## 📞 技术支持

如遇到问题，请：

1. 查看日志文件
2. 检查服务状态
3. 参考故障排查章节
4. 提交 Issue 到项目仓库

---

**更新日期**: 2025-11-21
**版本**: 1.1.0
