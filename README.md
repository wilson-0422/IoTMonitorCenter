# IoT Monitor Center - 物联网设备监控中心

## 项目简介

IoT Monitor Center 是一个基于 Python FastAPI 开发的物联网设备监控管理平台，提供设备注册管理、实时数据采集、告警规则配置、仪表盘可视化以及设备指令下发等核心功能。

## 技术栈

- **后端框架**: FastAPI (Python 3.11)
- **前端模板**: Jinja2 + Bootstrap 5 + Chart.js 4
- **数据库**: SQLite (SQLAlchemy ORM)
- **认证**: JWT Token + Session

## 功能特性

- **设备管理**: 设备注册、查询、状态管理、设备类型管理
- **实时数据采集**: 传感器数据上报 API、批量数据接入、实时数据查看
- **告警系统**: 告警规则配置（支持大于/小于/等于等多种条件）、告警触发、告警确认与解决
- **仪表盘**: 设备状态统计、设备类型分布、告警统计图表
- **数据可视化**: 设备指标趋势图（折线图/柱状图/饼图）
- **指令下发**: 设备指令发送、状态追踪
- **用户认证**: 基于角色的访问控制（管理员/操作员/查看者）

## 快速开始

### 环境要求

- Python 3.11+
- pip

### 安装依赖

```bash
cd repo
pip install -r requirements.txt
```

### 初始化数据库和种子数据

```bash
cd repo
python seed.py
```

### 启动服务

```bash
cd repo
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

或直接运行：

```bash
cd repo
python main.py
```

### 访问系统

打开浏览器访问: http://localhost:8000

### 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 操作员 | operator | operator123 |
| 查看者 | viewer | viewer123 |

## 项目结构

```
repo/
├── main.py                  # 应用入口
├── config.py                # 配置管理
├── database.py              # 数据库连接与初始化
├── seed.py                  # 种子数据脚本
├── requirements.txt         # 依赖清单
├── models/                  # 数据模型层
│   ├── __init__.py
│   ├── device.py            # 设备模型
│   ├── sensor_data.py       # 传感器数据模型
│   ├── alert_rule.py        # 告警规则模型
│   ├── alert_log.py         # 告警日志模型
│   ├── command.py           # 指令模型
│   └── user.py              # 用户模型
├── services/                # 业务逻辑层
│   ├── __init__.py
│   ├── device_service.py    # 设备服务
│   ├── data_service.py      # 数据服务
│   ├── alert_service.py     # 告警服务
│   ├── command_service.py   # 指令服务
│   └── user_service.py      # 用户服务
├── routes/                  # 路由层
│   ├── __init__.py
│   ├── device_routes.py     # 设备路由
│   ├── data_routes.py       # 数据路由
│   ├── alert_routes.py      # 告警路由
│   ├── command_routes.py    # 指令路由
│   ├── auth_routes.py       # 认证路由
│   └── dashboard_routes.py  # 仪表盘路由
├── middleware/               # 中间件
│   ├── __init__.py
│   └── auth.py              # 认证中间件
├── templates/               # Jinja2 模板
│   ├── base.html            # 基础布局
│   ├── index.html           # 仪表盘首页
│   ├── 404.html             # 404 页面
│   ├── 500.html             # 500 页面
│   ├── devices/             # 设备相关页面
│   │   ├── list.html        # 设备列表
│   │   ├── detail.html      # 设备详情
│   │   └── create.html      # 注册设备
│   ├── alerts/              # 告警相关页面
│   │   ├── list.html        # 告警记录
│   │   └── rules.html       # 告警规则
│   ├── commands/            # 指令管理页面
│   │   └── list.html        # 指令列表
│   ├── data/                # 数据可视化页面
│   │   └── visualize.html   # 数据可视化
│   └── auth/                # 认证页面
│       └── login.html       # 登录页
└── static/                  # 静态资源
    ├── css/
    │   └── style.css        # 自定义样式
    └── js/
        ├── dashboard.js     # 仪表盘图表
        ├── charts.js        # 图表工具函数
        └── device-detail.js # 设备详情图表
```

## API 接口

### 数据上报

- `POST /api/data/ingest` - 单条数据上报
- `POST /api/data/ingest/batch` - 批量数据上报
- `GET /api/data/live?device_serial=xxx` - 获取设备实时数据

### 设备管理

- `GET /devices` - 设备列表
- `GET /devices/{id}` - 设备详情
- `POST /devices/api/create` - 注册设备
- `POST /devices/api/{id}/update` - 更新设备
- `POST /devices/api/{id}/delete` - 删除设备
- `GET /devices/api/{id}/data` - 获取设备数据
- `GET /devices/api/{id}/aggregated` - 获取聚合数据

### 告警管理

- `GET /alerts` - 告警记录列表
- `GET /alerts/rules` - 告警规则列表
- `POST /alerts/api/rules/create` - 创建告警规则
- `POST /alerts/api/rules/{id}/delete` - 删除告警规则
- `POST /alerts/api/logs/{id}/acknowledge` - 确认告警
- `POST /alerts/api/logs/{id}/resolve` - 解决告警

### 指令管理

- `GET /commands` - 指令列表
- `POST /commands/api/send` - 发送指令
- `POST /commands/api/{id}/update-status` - 更新指令状态

## Docker 部署

```bash
docker build -t iot-monitor-center -f Dockerfile ..
docker run -p 8000:8000 -p 22:22 iot-monitor-center
```

## 许可证

MIT License