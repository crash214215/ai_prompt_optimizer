@echo off
REM 后端启动脚本 (Windows)

echo 启动AI提示词优化工具后端服务...

REM 检查虚拟环境
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo 安装依赖...
pip install -r requirements.txt

REM 检查.env文件
if not exist ".env" (
    echo 警告: .env文件不存在，请先配置环境变量
    echo 参考 .env.example 创建 .env 文件
    pause
    exit /b 1
)

REM 启动服务
echo 启动服务...
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause

