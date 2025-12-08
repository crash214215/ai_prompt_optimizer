FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 系统依赖（用于 cryptography 等）
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential libssl-dev libffi-dev && \
    rm -rf /var/lib/apt/lists/*

# 安装 Python 依赖
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# 复制项目代码
COPY . /app

# 复制并设置入口脚本
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

EXPOSE 8000

# 入口脚本负责生成密钥、等待数据库、建表
ENTRYPOINT ["/app/entrypoint.sh"]

# 生产中可按需开启 --workers/--proxy-headers 等
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

