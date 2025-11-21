# Backend Service - 中央后端服务

基于 FastAPI 的中央后端服务，负责事件接收、存储和查询。

## 功能特性

- ✅ 事件接收与存储
- ✅ 事件查询与过滤
- ✅ 统计分析接口
- ✅ 地图热力图数据
- ✅ RESTful API 设计

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并修改配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# 使用 SQLite（开发环境）
DATABASE_URL=sqlite:///./park_alert.db

# 或使用 PostgreSQL（生产环境）
# DATABASE_URL=postgresql://user:password@localhost:5432/park_alert
```

### 3. 初始化数据库

数据库会在首次启动时自动初始化。

## 运行

### 开发模式

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

或使用 Python 直接运行：

```bash
python -m app.main
```

### 生产模式

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API 文档

启动服务后访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API 端点

### 事件管理

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/events/ingest` | 接收新事件 |
| GET | `/api/events` | 查询事件列表 |
| GET | `/api/events/{event_id}` | 获取单个事件 |
| PATCH | `/api/events/{event_id}` | 更新事件状态 |

### 统计分析

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/api/stats/summary` | 统计摘要 |
| GET | `/api/stats/heatmap` | 热力图数据 |

### 系统

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| GET | `/` | API 信息 |

## 数据模型

### Event 事件

```json
{
  "event_id": "uuid",
  "event_type": "SMOKING | FALL | SMOKE | FIRE | TRASH | FIGHT",
  "source_device_id": "robot-001",
  "timestamp": "2025-11-21T10:20:30Z",
  "location": {
    "lat": 22.544,
    "lng": 114.032,
    "area_name": "3号入口",
    "map_x": 1234,
    "map_y": 567
  },
  "confidence": 0.87,
  "status": "NEW | CONFIRMED | DISMISSED | HANDLED",
  "raw_data": { ... },
  "media": {
    "snapshot_url": "https://.../snapshot.jpg",
    "clip_url": "https://.../clip.mp4"
  },
  "extra": { ... }
}
```

## 项目结构

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用主文件
│   ├── database.py          # 数据库配置
│   ├── models.py            # SQLAlchemy 模型
│   ├── schemas.py           # Pydantic schemas
│   └── routes/
│       ├── __init__.py
│       ├── events.py        # 事件路由
│       └── stats.py         # 统计路由
├── tests/                   # 测试文件
├── .env.example             # 环境变量示例
├── requirements.txt         # Python 依赖
└── README.md
```

## 开发

### 运行测试

```bash
pytest
```

### 数据库迁移（使用 Alembic）

```bash
# 初始化迁移
alembic init alembic

# 创建迁移
alembic revision --autogenerate -m "description"

# 执行迁移
alembic upgrade head
```

## 部署

### Docker 部署（即将支持）

```bash
docker build -t park-alert-backend .
docker run -p 8000:8000 park-alert-backend
```

### 使用 Nginx 反向代理

```nginx
location /api {
    proxy_pass http://localhost:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

## 故障排查

### 数据库连接失败

检查 `DATABASE_URL` 配置是否正确。

### CORS 错误

在 `.env` 中配置 `CORS_ORIGINS`：

```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

## 技术栈

- **FastAPI**: Web 框架
- **SQLAlchemy**: ORM
- **Pydantic**: 数据验证
- **PostgreSQL/SQLite**: 数据库
- **Uvicorn**: ASGI 服务器
