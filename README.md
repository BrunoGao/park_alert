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

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Docker (可选)

### 模块部署

#### 1. 边缘AI服务 (edge-ai)
```bash
cd edge-ai
pip install -r requirements.txt
python src/main.py
```

#### 2. 后端服务 (backend)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### 3. 前端大屏 (web-dashboard)
```bash
cd web-dashboard
npm install
npm run dev
```

#### 4. LLM解释服务 (llm-service)
```bash
cd llm-service
pip install -r requirements.txt
export OPENROUTER_API_KEY=your_key_here
uvicorn app.main:app --port 8001 --reload
```

## 文档

详细文档请查看 `docs/` 目录。

## 技术栈

- **边缘AI**: Python, YOLOv8, OpenCV, PyTorch
- **后端**: FastAPI, SQLAlchemy, PostgreSQL
- **前端**: Vue3, Vite, TypeScript, Element Plus
- **AI服务**: Claude API, OpenRouter

## 许可证

专有软件
