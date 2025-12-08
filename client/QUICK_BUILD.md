# 快速打包指南

## 一键打包

在 `client` 目录下运行：

```bash
build_exe.bat
```

## 打包前检查

1. **确保已安装依赖**：
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   ```

2. **测试程序是否正常运行**：
   ```bash
   python main.py
   ```

## 打包后测试

打包完成后，在 `dist` 目录下找到 `prompt_optimizer.exe`，双击运行测试。

## 文件大小

打包后的 exe 文件大约 50-100MB（取决于是否使用 UPX 压缩），这是正常的，因为包含了 Python 解释器和所有依赖库。

## 分发

将 `dist/prompt_optimizer.exe` 复制到目标机器即可运行，无需安装 Python。

