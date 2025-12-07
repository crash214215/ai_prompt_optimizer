# 部署指南

## 系统要求

- Python 3.8+
- MySQL 5.7+ 或 MySQL 8.0+
- 网络连接（用于调用AI API）

## 后端部署

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置数据库

#### 2.1 创建数据库

```bash
mysql -u root -p < init_db.sql
```

或者手动创建：

```sql
CREATE DATABASE prompt_optimizer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 2.2 配置数据库连接

创建 `.env` 文件（参考 `.env.example`）：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/prompt_optimizer
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENCRYPTION_KEY=your-32-byte-encryption-key-here
```

**重要提示：**
- `SECRET_KEY`: 用于JWT签名，应使用强随机字符串（至少32字符）
- `ENCRYPTION_KEY`: 用于加密API密钥，必须是44字符的base64字符串
  - 生成方式：`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`

### 3. 初始化默认数据

```bash
python init_default_data.py
```

这将创建：
- 5个默认模板（前端组件开发、后端API设计、数据分析、内容创作、代码优化）
- 测试用户（用户名：test，密码：test123）

### 4. 启动服务

#### 开发模式

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 生产模式（使用gunicorn）

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

#### 使用systemd（Linux）

创建服务文件 `/etc/systemd/system/prompt-optimizer.service`：

```ini
[Unit]
Description=AI Prompt Optimizer API
After=network.target mysql.service

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl enable prompt-optimizer
sudo systemctl start prompt-optimizer
```

### 5. 验证部署

访问 `http://localhost:8000/docs` 查看API文档。

## 客户端部署

### 1. 安装依赖

```bash
cd client
pip install -r requirements.txt
```

### 2. 配置服务器地址

首次运行时会使用默认地址 `http://localhost:8000`。

如需修改，可以在代码中修改 `client/utils/config.py` 或通过界面设置。

### 3. 运行客户端

```bash
python main.py
```

### 4. 打包为可执行文件（可选）

使用 PyInstaller：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "PromptOptimizer" main.py
```

## 配置模型

### 1. 注册/登录

首次使用需要注册账号，或使用测试账号：
- 用户名：test
- 密码：test123

### 2. 添加模型配置

1. 点击主界面的"模型配置"按钮
2. 填写配置信息：
   - **配置名称**：自定义名称，如"OpenAI GPT-4"
   - **提供者**：选择 "openai"
   - **API密钥**：您的OpenAI API密钥
   - **模型名称**：如 "gpt-3.5-turbo" 或 "gpt-4"

### 3. 使用优化功能

1. 选择模板（可选）
2. 输入您的需求
3. 选择模型配置
4. 点击"优化提示词"

## 常见问题

### 1. 数据库连接失败

- 检查MySQL服务是否运行
- 验证 `.env` 中的数据库连接信息
- 确认数据库用户有足够权限

### 2. API调用失败

- 检查API密钥是否正确
- 确认网络连接正常
- 查看后端日志了解详细错误

### 3. 客户端无法连接服务器

- 检查服务器地址是否正确
- 确认后端服务正在运行
- 检查防火墙设置

### 4. 加密密钥错误

如果遇到加密相关错误，确保：
- `ENCRYPTION_KEY` 是有效的Fernet密钥（44字符）
- 不要在生产环境中更改加密密钥（会导致无法解密已有数据）

## 安全建议

1. **生产环境配置**：
   - 使用强密码和密钥
   - 启用HTTPS
   - 限制CORS来源
   - 配置防火墙规则

2. **数据库安全**：
   - 使用专用数据库用户，限制权限
   - 定期备份数据库
   - 启用SSL连接（如需要）

3. **API密钥安全**：
   - 不要在代码中硬编码密钥
   - 定期轮换API密钥
   - 使用环境变量管理敏感信息

## 备份与恢复

### 备份数据库

```bash
mysqldump -u root -p prompt_optimizer > backup_$(date +%Y%m%d).sql
```

### 恢复数据库

```bash
mysql -u root -p prompt_optimizer < backup_20231205.sql
```

## 更新升级

1. 备份数据库
2. 停止服务
3. 更新代码
4. 安装新依赖：`pip install -r requirements.txt --upgrade`
5. 运行数据库迁移（如有）
6. 重启服务

