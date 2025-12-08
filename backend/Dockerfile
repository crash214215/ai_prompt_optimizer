FROM python:3.11-alpine3.19

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 1. 配置腾讯云Alpine 3.19源（仅保留main/community，无官方源）
RUN echo "https://mirrors.tencent.com/alpine/v3.19/main/" > /etc/apk/repositories && \
    echo "https://mirrors.tencent.com/alpine/v3.19/community/" >> /etc/apk/repositories

# 2. 安装编译依赖（Alpine 正确包名，无多余错误包）
# 核心：仅保留Alpine存在的包，musl-dev 已包含musl libc开发库
RUN apk add --no-cache \
    gcc \
    musl-dev \
    libffi-dev \
    openssl-dev \
    make \
    g++

# 3. 修复Python动态链接（解决symbol not found的关键）
RUN ldconfig /usr/local/lib

WORKDIR /app
COPY requirements.txt /app/requirements.txt
# 配置腾讯云pip源 + 安装依赖
RUN mkdir -p /root/.config/pip && \
    tee /root/.config/pip/pip.conf <<EOF
[global]
index-url = https://mirrors.cloud.tencent.com/pypi/simple
trusted-host = mirrors.cloud.tencent.com
timeout = 60
no-cache-dir = true
EOF

RUN pip install --upgrade setuptools wheel && \
    pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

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

