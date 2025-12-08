@echo off
chcp 65001 >nul
echo ========================================
echo 客户端打包脚本
echo ========================================
echo.

REM 检查是否安装了PyInstaller
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [错误] 未安装 PyInstaller
    echo 正在安装 PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] PyInstaller 安装失败
        pause
        exit /b 1
    )
)

echo [1/3] 清理旧的构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
REM 注意：不要删除 prompt_optimizer.spec 文件，它是打包必需的配置文件

echo [2/3] 检查 spec 文件...
if not exist prompt_optimizer.spec (
    echo [错误] 找不到 prompt_optimizer.spec 文件！
    echo 请确保在 client 目录下运行此脚本。
    pause
    exit /b 1
)

echo [3/4] 开始打包...
pyinstaller --clean --noconfirm prompt_optimizer.spec

if errorlevel 1 (
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [4/4] 打包完成！
echo.
echo 可执行文件位置: dist\prompt_optimizer.exe
echo.
echo 提示：
echo - 首次运行可能需要几秒钟启动
echo - 如果遇到缺少DLL的错误，请检查PyQt5是否正确安装
echo.
pause

