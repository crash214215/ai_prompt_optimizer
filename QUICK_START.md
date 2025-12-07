# 快速开始指南

## 5分钟快速体验

### 步骤1：准备数据库

```bash
# 登录MySQL
mysql -u root -p

# 执行初始化脚本
source backend/init_db.sql
# 或者
mysql -u root -p < backend/init_db.sql
```

### 步骤2：配置后端

```bash
cd backend

# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，至少配置以下内容：
# DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/prompt_optimizer
# SECRET_KEY=your-random-secret-key-at-least-32-chars
# ENCRYPTION_KEY=$(python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
```

### 步骤3：启动后端

```bash
# 安装依赖
pip install -r requirements.txt

# 初始化默认数据（创建模板和测试用户）
python init_default_data.py

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

访问 http://localhost:8000/docs 查看API文档。

### 步骤4：启动客户端

```bash
cd client

# 安装依赖
pip install -r requirements.txt

# 启动客户端
python main.py
```

### 步骤5：使用系统

1. **登录**：使用测试账号 `test/test123` 或注册新账号
2. **配置模型**：点击"模型配置"，添加OpenAI API密钥
3. **优化提示词**：输入需求，选择模板和模型，点击"优化"

## 常见问题

### Q: 数据库连接失败？

A: 检查：
- MySQL服务是否运行
- `.env` 中的 `DATABASE_URL` 是否正确
- 数据库用户是否有足够权限

### Q: 如何生成加密密钥？

A: 运行以下命令：
```python
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### Q: API调用失败？

A: 检查：
- OpenAI API密钥是否正确
- 网络连接是否正常
- 账户余额是否充足

### Q: 客户端无法连接服务器？

A: 检查：
- 后端服务是否运行
- 服务器地址是否正确（默认：http://localhost:8000）
- 防火墙设置

## 下一步

- 查看 [DEPLOYMENT.md](DEPLOYMENT.md) 了解详细部署说明
- 查看 [AI_Prompt_Optimizer_Architecture.md](AI_Prompt_Optimizer_Architecture.md) 了解系统架构

