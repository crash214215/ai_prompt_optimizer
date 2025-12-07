# 项目结构说明

## 目录结构

```
.
├── backend/                    # 后端服务
│   ├── app/                    # 应用主目录
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI应用入口
│   │   ├── database.py         # 数据库连接配置
│   │   ├── models.py           # SQLAlchemy数据模型
│   │   ├── schemas.py          # Pydantic数据模式
│   │   ├── auth.py             # JWT认证模块
│   │   ├── encryption.py       # 加密工具（API密钥加密）
│   │   └── routers/            # API路由
│   │       ├── __init__.py
│   │       ├── auth.py         # 认证路由（注册/登录）
│   │       ├── optimize.py     # 优化引擎路由
│   │       ├── templates.py    # 模板管理路由
│   │       ├── history.py      # 历史记录路由
│   │       └── config.py       # 模型配置路由
│   ├── services/               # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── optimizer.py        # 提示词优化服务
│   │   ├── template_service.py # 模板管理服务
│   │   └── history_service.py  # 历史记录服务
│   ├── utils/                  # 工具函数
│   │   ├── __init__.py
│   │   └── ai_providers.py     # AI模型提供者抽象
│   ├── requirements.txt        # Python依赖
│   ├── init_db.sql             # 数据库初始化脚本
│   ├── init_default_data.py   # 默认数据初始化脚本
│   ├── start.sh                # Linux/macOS启动脚本
│   └── start.bat               # Windows启动脚本
│
├── client/                     # 客户端应用
│   ├── api/                    # API客户端
│   │   ├── __init__.py
│   │   └── client.py           # REST API客户端封装
│   ├── ui/                     # UI界面
│   │   ├── __init__.py
│   │   ├── login_window.py     # 登录窗口
│   │   ├── main_window.py      # 主窗口
│   │   └── styles.py           # UI样式定义
│   ├── utils/                  # 工具函数
│   │   ├── __init__.py
│   │   └── config.py           # 配置管理
│   ├── main.py                 # 客户端入口
│   ├── requirements.txt        # Python依赖
│   └── start.bat               # Windows启动脚本
│
├── AI_Prompt_Optimizer_Architecture.md  # 系统架构文档
├── README.md                    # 项目说明
├── QUICK_START.md               # 快速开始指南
├── DEPLOYMENT.md                # 部署指南
├── PROJECT_STRUCTURE.md         # 本文件
└── .gitignore                   # Git忽略文件
```

## 核心模块说明

### 后端模块

#### app/main.py
- FastAPI应用入口
- 注册所有路由
- 配置CORS中间件
- 自动创建数据库表

#### app/models.py
- 定义所有数据库表模型：
  - `User`: 用户表
  - `Group`: 分组表
  - `Template`: 模板表
  - `ModelConfig`: 模型配置表
  - `History`: 历史记录表

#### app/auth.py
- JWT token生成和验证
- 密码哈希和验证
- 用户认证中间件

#### app/encryption.py
- API密钥加密/解密
- 使用Fernet对称加密

#### services/optimizer.py
- 核心优化逻辑
- 调用AI模型API
- 保存优化历史

#### utils/ai_providers.py
- AI模型提供者抽象接口
- OpenAI实现
- 可扩展支持其他模型

### 客户端模块

#### main.py
- 应用程序入口
- 管理登录和主窗口切换

#### ui/login_window.py
- 用户登录界面
- 用户注册对话框

#### ui/main_window.py
- 主界面
- 提示词优化功能
- 历史记录查看
- 模型配置管理

#### api/client.py
- REST API客户端封装
- 处理所有HTTP请求
- Token管理

## 数据流

1. **用户输入** → 客户端UI
2. **API请求** → 客户端API模块 → 后端API路由
3. **业务处理** → 服务层 → 数据库/AI API
4. **结果返回** → 客户端显示

## API端点

### 认证
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息

### 优化
- `POST /api/optimize` - 优化提示词

### 模板
- `GET /api/templates` - 获取模板列表
- `GET /api/templates/{id}` - 获取单个模板
- `POST /api/templates` - 创建模板

### 历史记录
- `GET /api/history` - 获取历史记录列表
- `GET /api/history/{id}` - 获取单个历史记录

### 配置
- `GET /api/config/models` - 获取模型配置列表
- `POST /api/config/models` - 创建模型配置
- `GET /api/config/models/{id}` - 获取单个模型配置

## 数据库表关系

```
users (用户)
  ├── model_configs (模型配置) - 一对多
  └── histories (历史记录) - 一对多

templates (模板)
  └── histories (历史记录) - 一对多

model_configs (模型配置)
  └── histories (历史记录) - 一对多
```

## 扩展点

1. **新增AI模型支持**：
   - 在 `utils/ai_providers.py` 中实现新的 `ModelProvider` 子类
   - 在 `create_provider` 函数中注册

2. **新增API端点**：
   - 在 `app/routers/` 中创建新路由文件
   - 在 `app/main.py` 中注册路由

3. **新增业务逻辑**：
   - 在 `services/` 中创建新服务类
   - 在路由中调用服务

4. **UI功能扩展**：
   - 在 `ui/main_window.py` 中添加新界面元素
   - 或创建新的窗口类

