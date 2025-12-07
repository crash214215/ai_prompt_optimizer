@echo off
REM 客户端启动脚本 (Windows)

echo 启动AI提示词优化工具客户端...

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

REM 启动客户端
echo 启动客户端...
python main.py

pause

