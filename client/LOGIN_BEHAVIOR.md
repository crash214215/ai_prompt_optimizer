# 登录行为说明

## 自动登录机制

客户端实现了**自动登录**功能，这是为了提升用户体验：

### 工作原理

1. **首次登录**：用户输入用户名和密码登录后，系统会保存 token 到本地配置文件
2. **再次启动**：客户端启动时会：
   - 检查是否有保存的 token
   - 如果有，自动验证 token 是否有效
   - 如果 token 有效，直接进入主窗口（跳过登录界面）
   - 如果 token 无效或过期，清除 token 并显示登录窗口

### 配置文件位置

- **Windows**: `C:\Users\<用户名>\.prompt_optimizer\config.json`
- **Linux/macOS**: `~/.prompt_optimizer/config.json`

### 退出登录

如果需要退出登录并重新登录：

1. 点击主窗口右上角的 **"退出登录"** 按钮
2. 确认退出后，会清除保存的 token
3. 自动返回到登录窗口

### 手动清除登录信息

如果需要手动清除登录信息，可以：

1. **删除配置文件**：
   ```bash
   # Windows
   del %USERPROFILE%\.prompt_optimizer\config.json
   
   # Linux/macOS
   rm ~/.prompt_optimizer/config.json
   ```

2. **或者修改代码**：在 `client/main.py` 中注释掉自动登录部分

### 安全说明

- Token 存储在本地配置文件中（未加密）
- Token 有过期时间（默认30分钟，可在后端配置）
- 如果 token 过期，会自动要求重新登录
- 建议在共享计算机上使用后退出登录

### 修改自动登录行为

如果不想使用自动登录，可以修改 `client/main.py`：

```python
# 注释掉这部分代码，强制每次都显示登录窗口
# saved_token = get_token()
# if saved_token:
#     ...
```

或者添加一个配置选项来控制是否启用自动登录。

