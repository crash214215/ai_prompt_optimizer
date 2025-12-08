from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# 用户相关
class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    role: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Token相关
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# 模板相关
class TemplateBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    content: str  # 直接存储结构描述
    is_public: bool = False

class TemplateCreate(TemplateBase):
    pass

class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    is_public: Optional[bool] = None

class TemplateResponse(TemplateBase):
    id: int
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# 模型配置相关
class ModelConfigBase(BaseModel):
    name: str
    provider: str
    api_key: Optional[str] = None  # 更新时可选，创建时必需
    endpoint: Optional[str] = None
    model_name: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    is_active: bool = True
    secret_key: Optional[str] = None  # 用于百度文心一言等需要secret_key的模型

class ModelConfigCreate(ModelConfigBase):
    pass

class ModelConfigResponse(BaseModel):
    id: int
    user_id: int
    name: str
    provider: str
    endpoint: Optional[str] = None
    model_name: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class ModelConfigUpdate(ModelConfigBase):
    """模型配置更新（用于PUT请求）"""
    pass

# 优化请求
class OptimizeRequest(BaseModel):
    input_text: str
    template_id: Optional[int] = None
    model_config_id: Optional[int] = None

class OptimizeResponse(BaseModel):
    optimized_prompt: str
    template_id: Optional[int] = None
    model_config_id: Optional[int] = None

# 历史记录相关
class HistoryResponse(BaseModel):
    id: int
    user_id: int
    input_text: str
    optimized_prompt: str
    model_config_id: Optional[int] = None
    template_id: Optional[int] = None
    tags: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class HistoryListResponse(BaseModel):
    items: List[HistoryResponse]
    total: int
    page: int
    page_size: int

