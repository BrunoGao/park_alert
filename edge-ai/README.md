# Edge AI Service - 边缘视频 AI 服务

基于 YOLOv8 的视频流实时检测服务，用于园区安全与环境监测。

## 功能特性

- ✅ 支持 RTSP 视频流、本地视频文件、摄像头输入
- ✅ 基于 YOLOv8 的目标检测
- ✅ 跌倒检测（姿态估计）
- ✅ 抽烟、烟雾、火焰、垃圾检测
- ✅ 事件自动推送到后端服务

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 下载模型（可选）

YOLOv8 模型会在首次运行时自动下载。如果需要手动下载：

```bash
# 在 models/ 目录下
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

## 配置

编辑 `configs/edge_config.yaml` 配置文件：

```yaml
# 设备信息
device:
  id: "robot-001"
  name: "巡逻机器人-1号"

# 视频源
video:
  source_type: "rtsp"  # rtsp, file, or camera
  rtsp_url: "rtsp://admin:password@192.168.1.100:554/stream"

# 后端服务
backend:
  url: "http://localhost:8000"
```

## 运行

### 开发模式

```bash
cd edge-ai
python src/main.py
```

### 使用本地视频文件测试

修改配置文件：
```yaml
video:
  source_type: "file"
  file_path: "/path/to/your/video.mp4"
```

### 使用摄像头测试

```yaml
video:
  source_type: "camera"
  camera_index: 0  # 默认摄像头
```

## 项目结构

```
edge-ai/
├── src/
│   ├── main.py              # 主程序入口
│   ├── config_loader.py     # 配置加载器
│   ├── video_stream.py      # 视频流读取
│   ├── detector.py          # YOLO 检测器 (Task-2)
│   ├── pose_estimator.py    # 姿态估计 (Task-3)
│   ├── event_builder.py     # 事件构建器 (Task-4)
│   └── event_sender.py      # 事件发送器 (Task-4)
├── models/                  # 模型文件目录
├── configs/
│   └── edge_config.yaml     # 配置文件
├── logs/                    # 日志目录
└── requirements.txt         # Python 依赖
```

## 开发计划

- [x] **Task-1**: 项目骨架与视频流读取
- [ ] **Task-2**: 集成 YOLOv8 检测器
- [ ] **Task-3**: 实现跌倒检测规则
- [ ] **Task-4**: 事件构建与推送

## 检测类型

| 类型 | 状态 | 说明 |
|------|------|------|
| 垃圾检测 | 计划中 | 检测垃圾袋、瓶子等 |
| 烟雾/火焰 | 计划中 | 检测烟雾和火焰 |
| 跌倒检测 | 计划中 | 基于姿态估计 |
| 抽烟检测 | 计划中 | 手部到嘴部距离规则 |
| 打架检测 | 计划中 | 多人剧烈运动检测 |

## 故障排查

### 无法连接 RTSP 流

1. 检查网络连接
2. 验证 RTSP URL 格式
3. 检查摄像头用户名密码

### 模型下载失败

手动下载模型到 `models/` 目录：
```bash
cd models
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

### 内存占用过高

调整配置文件中的参数：
```yaml
video:
  resize_width: 640  # 降低分辨率
  resize_height: 480
  frame_skip: 5      # 增加跳帧数
```

## 依赖说明

- `opencv-python`: 视频处理
- `ultralytics`: YOLOv8 推理
- `torch`: PyTorch 深度学习框架
- `loguru`: 日志记录
- `pyyaml`: 配置文件解析
