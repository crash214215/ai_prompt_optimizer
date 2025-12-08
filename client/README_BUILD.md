# 客户端打包说明

## 环境要求

- Python 3.8 或更高版本
- Windows 操作系统
- 已安装所有依赖包（见 `requirements.txt`）

## 打包步骤

### 方法一：使用批处理脚本（推荐）

1. 打开命令提示符（CMD）或 PowerShell
2. 进入客户端目录：
   ```bash
   cd client
   ```
3. 运行打包脚本：
   ```bash
   build_exe.bat
   ```

### 方法二：手动打包

1. 安装 PyInstaller：
   ```bash
   pip install pyinstaller
   ```

2. 进入客户端目录：
   ```bash
   cd client
   ```

3. 运行 PyInstaller：
   ```bash
   pyinstaller --clean --noconfirm prompt_optimizer.spec
   ```

4. 打包完成后，可执行文件位于 `dist/prompt_optimizer.exe`

## 打包选项说明

### prompt_optimizer.spec 文件说明

- `console=False`: 不显示控制台窗口（GUI应用）
- `upx=True`: 使用 UPX 压缩（如果已安装）
- `name='prompt_optimizer'`: 生成的可执行文件名称
- `hiddenimports`: 需要显式导入的模块列表

### 自定义选项

如果需要修改打包选项，可以编辑 `prompt_optimizer.spec` 文件：

- **添加图标**：在 `exe` 部分的 `icon` 参数中指定图标文件路径（例如：`icon='icon.ico'`）
- **单文件模式**：当前配置为单文件模式，所有依赖都打包到一个exe文件中
- **添加数据文件**：在 `a.datas` 中添加需要包含的数据文件

## 常见问题

### 1. 打包后的exe文件很大

这是正常的，因为 PyInstaller 会将 Python 解释器和所有依赖库打包进去。可以使用 UPX 压缩来减小文件大小。

### 2. 杀毒软件报毒

PyInstaller 打包的程序可能被某些杀毒软件误报。这是误报，可以：
- 将 exe 文件添加到杀毒软件白名单
- 使用代码签名证书签名 exe 文件

### 3. 缺少 DLL 文件

如果运行时提示缺少 DLL，可能需要：
- 安装 Visual C++ Redistributable
- 检查 PyQt5 是否正确安装

### 4. 首次启动较慢

首次启动需要解压临时文件，可能需要几秒钟，这是正常现象。

## 分发说明

打包完成后，可以：

1. **直接分发**：将 `dist/prompt_optimizer.exe` 分发给用户
2. **创建安装包**：使用 Inno Setup 或 NSIS 创建安装程序
3. **代码签名**：使用代码签名证书签名 exe 文件，提高用户信任度

## 测试打包结果

打包完成后，建议：

1. 在没有安装 Python 的 Windows 机器上测试
2. 测试所有功能是否正常
3. 检查配置文件读写是否正常（配置文件位于 `%USERPROFILE%\.prompt_optimizer\config.json`）

