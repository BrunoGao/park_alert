# LLM Service - 大模型解释服务

基于 FastAPI 和 Claude 的 AI 解释与分析服务，为园区告警事件提供智能解释、总结和问答功能。

## 功能特性

- ✅ 单事件智能解释
- ✅ 多事件总结与洞察
- ✅ 自然语言问答助手
- ✅ 支持 Anthropic Claude 和 OpenRouter

## 技术栈

- **FastAPI**: Web 框架
- **Anthropic Claude**: 大语言模型
- **OpenRouter**: 备选 LLM 提供商
- **Pydantic**: 数据验证

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

选择一种 API 配置方式：

**选项 1：使用 Anthropic Claude（推荐）**

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

**选项 2：使用 OpenRouter**

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=anthropic/claude-3-sonnet
```

## 运行

### 开发模式

```bash
cd llm-service
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

或使用 Python 直接运行：

```bash
python -m app.main
```

### 生产模式

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 4
```

## API 文档

启动服务后访问：

- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

## API 端点

### LLM 服务

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/llm/explain-event` | 解释单个事件 |
| POST | `/llm/summary` | 生成事件总结 |
| POST | `/llm/qa` | 问答助手 |

### 系统

| 方法 | 端点 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| GET | `/` | API 信息 |

## 使用示例

### 1. 解释单个事件

```bash
curl -X POST "http://localhost:8001/llm/explain-event" \
  -H "Content-Type: application/json" \
  -d '{
    "event": {
      "event_id": "123",
      "event_type": "SMOKING",
      "source_device_id": "robot-001",
      "timestamp": "2025-11-21T10:20:30Z",
      "location": {"area_name": "3号入口"},
      "confidence": 0.87,
      "status": "NEW"
    }
  }'
```

响应：

```json
{
  "explanation": "检测到有人员在3号入口区域吸烟...",
  "suggestion": "建议立即派遣工作人员前往现场劝阻...",
  "severity": "MEDIUM"
}
```

### 2. 生成事件总结

```bash
curl -X POST "http://localhost:8001/llm/summary" \
  -H "Content-Type: application/json" \
  -d '{
    "events": [...],
    "time_range": {
      "from": "2025-11-21T00:00:00Z",
      "to": "2025-11-21T23:59:59Z"
    }
  }'
```

### 3. 问答助手

```bash
curl -X POST "http://localhost:8001/llm/qa" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "如何处理跌倒告警？"
  }'
```

## 项目结构

```
llm-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用主文件
│   ├── claude_client.py     # Claude API 客户端
│   ├── schemas.py           # Pydantic schemas
│   └── routes/
│       ├── __init__.py
│       └── llm.py           # LLM 路由
├── tests/                   # 测试文件
├── .env.example             # 环境变量示例
├── requirements.txt         # Python 依赖
└── README.md
```

## Claude 客户端

`claude_client.py` 封装了与 Claude API 的交互：

```python
from app.claude_client import claude_client

# 调用 Claude
response = claude_client.call_claude(
    messages=[{"role": "user", "content": "你好"}],
    system="你是一个助手",
    max_tokens=512,
    temperature=0.7
)
```

## 提示词工程

服务使用专门优化的提示词来确保：

1. **事件解释准确**：结合事件类型、位置、置信度等信息
2. **建议可执行**：提供具体、可操作的处理建议
3. **严重程度合理**：基于事件类型和上下文评估

## 开发计划

- [x] **Task-10**: 项目骨架
- [x] **Task-11**: 事件解释接口
- [ ] 优化提示词模板
- [ ] 添加事件历史上下文
- [ ] 集成后端 API 调用（QA 功能）
- [ ] 实现缓存机制

## 性能优化

### 响应时间

- 事件解释：通常 2-5 秒
- 事件总结：通常 5-10 秒
- QA 问答：通常 2-4 秒

### 成本控制

- 使用较小的 `max_tokens` 限制
- 缓存常见问题的回答
- 合理设置 `temperature`

## 故障排查

### API 密钥错误

检查 `.env` 文件中的 API 密钥配置。

### Claude API 调用失败

1. 检查网络连接
2. 验证 API 密钥有效性
3. 查看日志了解具体错误

### JSON 解析失败

如果 Claude 返回的不是有效 JSON，服务会使用降级处理返回原始文本。

## 许可证

专有软件
