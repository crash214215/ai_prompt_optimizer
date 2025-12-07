# 管理员权限说明

## 权限变更

根据需求变更，大模型API密钥配置现在**仅限管理员**操作。

## 权限划分

### 管理员权限
- ✅ 查看所有模型配置（包括未激活的）
- ✅ 创建新的模型配置
- ✅ 编辑现有模型配置
- ✅ 删除模型配置
- ✅ 启用/禁用模型配置

### 普通用户权限
- ✅ 查看已激活的模型配置
- ✅ 使用已激活的模型进行优化
- ❌ 不能创建、编辑或删除模型配置
- ❌ 不能查看未激活的配置

## 后端实现

### 权限检查

#### 管理员验证函数
```python
def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """获取当前管理员用户"""
    if current_user.role != UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user
```

#### API端点权限

| 端点 | 方法 | 权限要求 |
|------|------|----------|
| `/api/config/models` | GET | 所有用户（普通用户只能看到激活的） |
| `/api/config/models` | POST | 仅管理员 |
| `/api/config/models/{id}` | GET | 所有用户（普通用户只能查看激活的） |
| `/api/config/models/{id}` | PUT | 仅管理员 |
| `/api/config/models/{id}` | DELETE | 仅管理员 |

### 数据访问控制

- **普通用户查询**：只返回 `is_active=True` 的配置
- **管理员查询**：返回所有配置（包括未激活的）
- **优化服务**：所有用户都可以使用已激活的配置进行优化

## 客户端实现

### 界面控制

1. **模型配置按钮**：
   - 管理员：显示"模型配置管理"按钮
   - 普通用户：按钮隐藏

2. **配置管理界面**（仅管理员可见）：
   - 配置列表表格（显示所有配置）
   - 添加配置按钮
   - 编辑配置按钮
   - 删除配置按钮
   - 激活/禁用状态显示

3. **模型选择**（所有用户）：
   - 下拉框只显示已激活的模型
   - 普通用户和管理员都可以使用

### 权限检查流程

1. 登录后检查用户角色
2. 根据角色显示/隐藏管理员功能
3. 所有API调用都会在后端进行权限验证

## 创建管理员账号

### 方法1：通过数据库直接创建

```sql
-- 更新现有用户为管理员
UPDATE users SET role = 'admin' WHERE username = 'your_username';

-- 或创建新管理员
INSERT INTO users (username, email, password_hash, role) 
VALUES ('admin', 'admin@example.com', '$2b$12$...', 'admin');
```

### 方法2：通过代码创建

在 `init_default_data.py` 中已有管理员用户创建逻辑，或手动运行：

```python
from app.database import SessionLocal
from app.models import User
from app.auth import get_password_hash

db = SessionLocal()
admin = User(
    username="admin",
    email="admin@example.com",
    password_hash=get_password_hash("your_password"),
    role=UserRole.admin
)
db.add(admin)
db.commit()
```

## 使用说明

### 管理员操作

1. **登录管理员账号**
2. **配置模型**：
   - 点击"模型配置管理"按钮
   - 点击"添加配置"创建新配置
   - 填写配置信息并保存
3. **管理配置**：
   - 在列表中查看所有配置
   - 点击"编辑"修改配置
   - 点击"删除"删除配置
   - 通过"激活状态"启用/禁用配置

### 普通用户操作

1. **登录普通账号**
2. **使用模型**：
   - 在主窗口的"选择模型"下拉框中选择已激活的模型
   - 进行提示词优化
3. **无法配置**：
   - 看不到"模型配置管理"按钮
   - 无法创建、编辑或删除配置

## 安全说明

1. **权限验证**：
   - 前端隐藏管理员功能
   - 后端强制验证权限
   - 双重保护确保安全

2. **API密钥安全**：
   - 所有API密钥加密存储
   - 只有管理员可以配置
   - 普通用户无法查看密钥

3. **配置隔离**：
   - 普通用户只能看到激活的配置
   - 未激活的配置对普通用户不可见
   - 管理员可以管理所有配置

## 故障排除

### 普通用户看不到模型

- 检查是否有管理员已配置模型
- 检查模型配置是否已激活（`is_active=True`）
- 联系管理员激活模型配置

### 管理员无法配置

- 检查用户角色是否为 `admin`
- 检查后端日志查看权限错误
- 确认JWT token包含正确的用户信息

### 权限错误

如果遇到"需要管理员权限"错误：
1. 确认当前登录用户是管理员
2. 检查数据库中的用户角色字段
3. 重新登录刷新token

