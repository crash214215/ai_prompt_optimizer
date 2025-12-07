# AI提示词优化工具 - MVP版本

## 项目简介

这是一个AI提示词优化工具系统，通过AI大模型将用户输入的模糊需求转化为结构化的优质提示词。

## 技术栈

- **后端**: FastAPI + SQLAlchemy + MySQL
- **客户端**: PyQt5
- **AI集成**: OpenAI API

## 项目结构

```
.
├── backend/          # 后端服务
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI应用入口
│   │   ├── database.py      # 数据库连接
│   │   ├── models.py        # 数据库模型
│   │   ├── schemas.py       # Pydantic模型
│   │   ├── auth.py          # JWT认证
│   │   ├── encryption.py    # 加密工具
│   │   └── routers/         # API路由
│   │       ├── __init__.py
│   │       ├── auth.py      # 认证路由
│   │       ├── optimize.py  # 优化引擎路由
│   │       ├── templates.py # 模板管理路由
│   │       └── history.py   # 历史记录路由
│   ├── services/            # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── optimizer.py     # 提示词优化引擎
│   │   ├── template_service.py
│   │   └── history_service.py
│   ├── utils/               # 工具函数
│   │   ├── __init__.py
│   │   └── ai_providers.py  # AI模型提供者抽象
│   ├── requirements.txt
│   ├── .env.example
│   └── init_db.sql          # 数据库初始化脚本
├── client/          # 客户端应用
│   ├── main.py      # 客户端入口
│   ├── ui/          # UI界面
│   │   ├── __init__.py
│   │   ├── login_window.py
│   │   ├── main_window.py
│   │   └── styles.py
│   ├── api/         # API客户端
│   │   ├── __init__.py
│   │   └── client.py
│   ├── utils/       # 工具函数
│   │   ├── __init__.py
│   │   └── config.py
│   └── requirements.txt
└── README.md
```

## 快速开始

### 前置要求

- Python 3.8+
- MySQL 5.7+ 或 MySQL 8.0+
- OpenAI API密钥（或其他支持的AI模型API密钥）

### 1. 数据库设置

创建MySQL数据库并执行初始化脚本：

```bash
mysql -u root -p < backend/init_db.sql
```

### 2. 后端服务

#### 方式一：使用启动脚本（推荐）

**Windows:**
```bash
cd backend
start.bat
```

**Linux/macOS:**
```bash
cd backend
chmod +x start.sh
./start.sh
```

#### 方式二：手动启动

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 文件，配置数据库连接和JWT密钥
# 生成加密密钥: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
python init_default_data.py  # 初始化默认数据
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**重要配置项：**
- `DATABASE_URL`: MySQL数据库连接字符串
- `SECRET_KEY`: JWT签名密钥（至少32字符）
- `ENCRYPTION_KEY`: API密钥加密密钥（44字符的base64字符串）

### 3. 客户端

#### 方式一：使用启动脚本（推荐）

**Windows:**
```bash
cd client
start.bat
```

#### 方式二：手动启动

```bash
cd client
pip install -r requirements.txt
python main.py
```

### 4. 首次使用

1. **注册账号**：在登录界面点击"注册"，创建新账号
   - 或使用测试账号：用户名 `test`，密码 `test123`

2. **配置模型**：
   - 登录后点击"模型配置"按钮
   - 填写OpenAI API密钥和模型名称
   - 保存配置

3. **开始优化**：
   - 选择模板（可选）
   - 输入您的需求
   - 选择模型配置
   - 点击"优化提示词"

## MVP功能

- ✅ 用户注册和登录（JWT认证）
- ✅ 提示词优化（集成OpenAI）
- ✅ 模板管理（硬编码3-5个模板）
- ✅ 历史记录查看

## 开发计划

详见 `AI_Prompt_Optimizer_Architecture.md`

