# Web Dashboard - 监控大屏前端

基于 Vue3 + TypeScript + Element Plus 的园区安全监控大屏前端应用。

## 功能特性

- ✅ 实时告警列表展示
- ✅ 告警统计与分析
- ✅ 地图热力图（计划中）
- ✅ 响应式大屏布局
- ✅ 自动刷新数据

## 技术栈

- **Vue 3** - 渐进式 JavaScript 框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **Element Plus** - UI 组件库
- **Vue Router** - 路由管理
- **Pinia** - 状态管理
- **Axios** - HTTP 客户端
- **Day.js** - 日期处理

## 开发环境要求

- Node.js 18+
- npm 或 pnpm

## 安装

```bash
cd web-dashboard
npm install
```

## 配置

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 配置后端 API 地址：

```env
VITE_API_BASE_URL=http://localhost:8000
```

## 运行

### 开发模式

```bash
npm run dev
```

访问: http://localhost:5173

### 构建生产版本

```bash
npm run build
```

### 预览生产构建

```bash
npm run preview
```

## 项目结构

```
web-dashboard/
├── src/
│   ├── api/              # API 客户端
│   │   ├── client.ts     # HTTP 客户端
│   │   └── events.ts     # 事件 API
│   ├── assets/           # 静态资源
│   ├── components/       # 可复用组件
│   ├── router/           # 路由配置
│   │   └── index.ts
│   ├── stores/           # Pinia stores
│   │   └── event.ts      # 事件状态管理
│   ├── types/            # TypeScript 类型定义
│   │   └── event.ts      # 事件类型
│   ├── views/            # 页面组件
│   │   └── Dashboard.vue # 监控大屏
│   ├── App.vue           # 根组件
│   └── main.ts           # 应用入口
├── public/               # 公共静态资源
├── .env.example          # 环境变量示例
├── index.html            # HTML 模板
├── package.json          # 依赖配置
├── tsconfig.json         # TypeScript 配置
└── vite.config.ts        # Vite 配置
```

## 页面说明

### Dashboard 监控大屏

主监控页面，三栏布局：

- **左侧栏**: 告警统计、状态分布
- **中间栏**: 园区地图（待实现）
- **右侧栏**: 实时告警列表

特性：
- 每 30 秒自动刷新数据
- 点击告警项可查看详情（待实现）
- 响应式布局适配不同屏幕

## API 集成

与后端 API 的集成示例：

```typescript
import { getEvents, getStatsSummary } from '@/api/events'

// 获取事件列表
const events = await getEvents({ page: 1, page_size: 20 })

// 获取统计数据
const stats = await getStatsSummary(7)
```

## 开发计划

- [x] **Task-8**: 项目骨架与基础页面
- [ ] **Task-9**: 完善大屏组件与交互
- [ ] 集成地图组件
- [ ] 事件详情弹窗
- [ ] AI 解释集成
- [ ] 实时 WebSocket 推送

## 故障排查

### API 请求失败

1. 检查 `.env` 中的 `VITE_API_BASE_URL` 配置
2. 确保后端服务正在运行
3. 检查浏览器控制台网络请求

### Element Plus 样式问题

确保在 `main.ts` 中导入了 Element Plus 样式：

```typescript
import 'element-plus/dist/index.css'
```
