# 环境变量配置说明

由于 `.env` 文件被 Git 忽略，请手动创建 `.env` 文件。

## 快速创建

```bash
cd backend
cp env.example .env
# 然后编辑 .env 文件，填写实际配置值
```

## 必需配置项

### 1. DATABASE_URL
MySQL数据库连接字符串

```env
DATABASE_URL=mysql+pymysql://用户名:密码@主机:端口/数据库名
```

示例：
```env
DATABASE_URL=mysql+pymysql://root:mypassword@localhost:3306/prompt_optimizer
```

### 2. SECRET_KEY
JWT签名密钥，至少32字符

生成方式：
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

示例：
```env
SECRET_KEY=your-very-long-random-secret-key-at-least-32-characters-long
```

### 3. ENCRYPTION_KEY
API密钥加密密钥，必须是44字符的base64字符串

生成方式：
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

示例：
```env
ENCRYPTION_KEY=your-44-character-base64-encoded-encryption-key-here
```

## 可选配置项

### ALGORITHM
JWT算法，默认 HS256
```env
ALGORITHM=HS256
```

### ACCESS_TOKEN_EXPIRE_MINUTES
Token过期时间（分钟），默认30
```env
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 完整配置示例

```env
# 数据库配置
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/prompt_optimizer

# JWT配置
SECRET_KEY=your-secret-key-here-change-in-production-minimum-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 加密配置
ENCRYPTION_KEY=your-32-byte-encryption-key-base64-encoded-44-chars
```

## 注意事项

1. **不要提交 `.env` 文件到版本控制**
2. **生产环境必须使用强密钥**
3. **不要在生产环境中更改 `ENCRYPTION_KEY`**（会导致无法解密已有数据）
4. **定期轮换 `SECRET_KEY`**（需要用户重新登录）

## 验证配置

启动服务后，访问 `http://localhost:8000/health` 检查服务是否正常运行。

如果出现数据库连接错误，检查 `DATABASE_URL` 配置是否正确。

