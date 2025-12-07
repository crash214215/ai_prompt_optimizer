# 模型提供者支持说明

## 支持的模型提供者

系统现在支持以下AI模型提供者：

### 1. OpenAI
- **提供者代码**: `openai`
- **支持模型**:
  - gpt-4
  - gpt-4-turbo
  - gpt-3.5-turbo
  - gpt-3.5-turbo-16k
- **所需配置**:
  - API Key（必需）

### 2. 百度文心一言
- **提供者代码**: `baidu`
- **支持模型**:
  - ernie-bot-turbo
  - ernie-bot
  - ernie-bot-4
  - ernie-bot-8k
- **所需配置**:
  - API Key（必需）
  - Secret Key（必需）

### 3. 阿里通义千问
- **提供者代码**: `qwen`
- **支持模型**:
  - qwen-turbo
  - qwen-plus
  - qwen-max
  - qwen-max-longcontext
- **所需配置**:
  - API Key（必需）

### 4. 智谱AI (GLM)
- **提供者代码**: `zhipu`
- **支持模型**:
  - glm-4
  - glm-4-plus
  - glm-3-turbo
  - glm-4-flash
- **所需配置**:
  - API Key（必需）

### 5. 字节跳动豆包
- **提供者代码**: `doubao`
- **支持模型**:
  - doubao-pro-4k
  - doubao-pro-32k
  - doubao-lite-4k
  - doubao-lite-32k
- **所需配置**:
  - API Key（必需）

### 6. 月之暗面Kimi
- **提供者代码**: `kimi`
- **支持模型**:
  - moonshot-v1-8k
  - moonshot-v1-32k
  - moonshot-v1-128k
- **所需配置**:
  - API Key（必需）

### 7. DeepSeek
- **提供者代码**: `deepseek`
- **支持模型**:
  - deepseek-chat
  - deepseek-coder
- **所需配置**:
  - API Key（必需）

## 配置方法

### 客户端配置

1. 点击主窗口右上角的 **"模型配置"** 按钮
2. 填写配置信息：
   - **配置名称**: 自定义名称，如 "OpenAI GPT-4"
   - **提供者**: 从下拉框选择（openai/baidu/qwen/zhipu）
   - **API密钥**: 输入对应的API密钥
   - **Secret Key**: 仅百度文心一言需要填写
   - **模型名称**: 从下拉框选择（根据提供者自动更新）
3. 点击 **"确定"** 保存配置

### 获取API密钥

#### OpenAI
- 访问: https://platform.openai.com/api-keys
- 注册账号并创建API密钥

#### 百度文心一言
- 访问: https://cloud.baidu.com/product/wenxinworkshop
- 注册百度智能云账号
- 创建应用获取 API Key 和 Secret Key

#### 阿里通义千问
- 访问: https://dashscope.aliyuncs.com/
- 注册阿里云账号
- 开通通义千问服务并获取API密钥

#### 智谱AI
- 访问: https://open.bigmodel.cn/
- 注册账号并创建API密钥

#### 字节跳动豆包
- 访问: https://www.volcengine.com/product/doubao
- 注册火山引擎账号
- 开通豆包服务并获取API密钥

#### 月之暗面Kimi
- 访问: https://platform.moonshot.cn/
- 注册账号并创建API密钥

#### DeepSeek
- 访问: https://platform.deepseek.com/
- 注册账号并创建API密钥

## 后端实现

### 模型提供者类

所有模型提供者都实现了 `ModelProvider` 抽象基类：

```python
class ModelProvider(ABC):
    @abstractmethod
    def optimize_prompt(self, input_text: str, template_content: Optional[Dict[str, Any]] = None) -> str:
        pass
```

### 添加新模型提供者

要添加新的模型提供者：

1. 在 `backend/utils/ai_providers.py` 中创建新的提供者类
2. 实现 `optimize_prompt` 方法
3. 在 `create_provider` 函数中添加新的提供者类型
4. 更新客户端UI中的提供者列表和模型列表

### 安全说明

- 所有API密钥都使用Fernet加密存储在数据库中
- Secret Key（如百度）也会加密存储
- 密钥在传输过程中使用HTTPS（生产环境建议）

## 使用示例

### 配置多个模型

可以配置多个不同提供者的模型，在使用时从下拉框选择：

1. 配置 OpenAI GPT-4
2. 配置 百度文心一言
3. 配置 通义千问
4. 在优化时选择要使用的模型

### 切换模型

在主窗口的"选择模型"下拉框中，可以选择已配置的任意模型进行优化。

## 故障排除

### API调用失败

1. **检查API密钥**: 确保API密钥正确且有效
2. **检查网络连接**: 确保能访问对应的API服务
3. **检查账户余额**: 某些服务需要账户有足够余额
4. **查看错误信息**: 错误信息会显示具体的失败原因

### 百度文心一言特殊说明

- 需要同时提供 API Key 和 Secret Key
- Secret Key 用于获取访问令牌（Access Token）
- 访问令牌会自动获取和刷新

### 模型列表不更新

- 确保选择了正确的提供者
- 模型列表会根据提供者自动更新
- 如果列表为空，检查代码中的模型列表定义

## 技术实现

### 后端架构

- **抽象层**: `ModelProvider` 抽象基类
- **实现层**: 各提供者的具体实现类
- **工厂模式**: `create_provider` 函数创建提供者实例
- **加密存储**: 使用Fernet对称加密存储敏感信息

### 客户端架构

- **动态UI**: 根据提供者动态显示/隐藏字段
- **下拉选择**: 模型名称使用下拉框，避免输入错误
- **参数验证**: 客户端验证必填字段

## 未来扩展

可以轻松添加更多模型提供者：
- 月之暗面 (Kimi)
- 豆包 (字节跳动)
- 其他兼容OpenAI API格式的模型

