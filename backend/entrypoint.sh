#!/bin/sh
set -e

# 生成 SECRET_KEY 和 ENCRYPTION_KEY（如未提供）
if [ -z "$SECRET_KEY" ]; then
  SECRET_KEY=$(python - <<'PY'
import secrets
print(secrets.token_urlsafe(32))
PY
)
  export SECRET_KEY
  echo "[entrypoint] 未提供 SECRET_KEY，已自动生成（仅容器生命周期有效）"
fi

if [ -z "$ENCRYPTION_KEY" ]; then
  ENCRYPTION_KEY=$(python - <<'PY'
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
PY
)
  export ENCRYPTION_KEY
  echo "[entrypoint] 未提供 ENCRYPTION_KEY，已自动生成（仅容器生命周期有效）"
fi

# 如果未提供 DATABASE_URL，使用内部 MySQL 服务默认值
if [ -z "$DATABASE_URL" ]; then
  export DATABASE_URL="mysql+pymysql://prompt_user:prompt_pass@db:3306/prompt_optimizer"
  echo "[entrypoint] 未提供 DATABASE_URL，使用默认内部 MySQL: $DATABASE_URL"
fi

# 等待数据库服务可用
echo "[entrypoint] 等待数据库服务可用..."
python - <<'PY'
import sys
import time
import os
import pymysql

url = os.environ["DATABASE_URL"]
# 期望格式: mysql+pymysql://user:pass@host:port/db
import re
m = re.match(r"mysql\+pymysql://([^:]+):([^@]+)@([^:]+):(\d+)/(.+)", url)
if not m:
    print(f"无效的 DATABASE_URL: {url}")
    sys.exit(1)
user, pwd, host, port, db = m.groups()

for i in range(30):
    try:
        conn = pymysql.connect(host=host, port=int(port), user=user, password=pwd, database=db, connect_timeout=3)
        conn.close()
        print("数据库可用")
        sys.exit(0)
    except Exception as e:
        print(f"等待数据库... {i+1}/30 原因: {e}")
        time.sleep(2)

print("数据库连接超时")
sys.exit(1)
PY

# 建表
echo "[entrypoint] 创建数据库表..."
python - <<'PY'
# 导入所有模型类，确保它们注册到 Base.metadata
from app.models import User, Group, Template, ModelConfig, History
from app.database import Base, engine
Base.metadata.create_all(bind=engine)
print("建表完成")
PY

# 初始化默认数据（模板 + 默认用户）
echo "[entrypoint] 初始化默认数据..."
python init_default_data.py
echo "[entrypoint] 默认数据初始化完成"

echo "[entrypoint] 启动应用: $*"
exec "$@"

