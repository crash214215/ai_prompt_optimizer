from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..auth import get_current_user, get_current_admin_user
from ..models import User, ModelConfig, UserRole
from ..schemas import ModelConfigCreate, ModelConfigResponse
from ..encryption import encrypt_data, decrypt_data

router = APIRouter(prefix="/api/config", tags=["配置"])

@router.get("/models", response_model=List[ModelConfigResponse])
def get_model_configs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取模型配置列表（普通用户只能看到激活的，管理员可以看到所有）"""
    if current_user.role == UserRole.admin:
        # 管理员可以看到所有配置
        configs = db.query(ModelConfig).all()
    else:
        # 普通用户只能看到激活的配置
        configs = db.query(ModelConfig).filter(
            ModelConfig.is_active == True
        ).all()
    return configs

@router.get("/models/admin", response_model=List[ModelConfigResponse])
def get_admin_model_configs(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """管理员获取所有模型配置列表（包括未激活的）"""
    configs = db.query(ModelConfig).all()
    return configs

@router.post("/models", response_model=ModelConfigResponse, status_code=status.HTTP_201_CREATED)
def create_model_config(
    config_data: ModelConfigCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """创建模型配置（仅管理员）"""
    if not config_data.api_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="创建配置时必须提供API密钥"
        )
    # 加密API密钥
    encrypted_key = encrypt_data(config_data.api_key)
    
    # 处理参数，如果有secret_key也需要加密
    parameters = config_data.parameters or {}
    if config_data.secret_key:
        parameters["secret_key"] = encrypt_data(config_data.secret_key)
    
    config = ModelConfig(
        user_id=current_user.id,  # 记录创建者
        name=config_data.name,
        provider=config_data.provider,
        encrypted_api_key=encrypted_key,
        endpoint=config_data.endpoint,
        model_name=config_data.model_name,
        parameters=parameters if parameters else None,
        is_active=config_data.is_active
    )
    db.add(config)
    db.commit()
    db.refresh(config)
    
    return config

@router.put("/models/{config_id}", response_model=ModelConfigResponse)
def update_model_config(
    config_id: int,
    config_data: ModelConfigCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新模型配置（仅管理员）"""
    config = db.query(ModelConfig).filter(ModelConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 更新配置
    config.name = config_data.name
    config.provider = config_data.provider
    # 如果提供了新的API密钥，则更新
    if config_data.api_key:
        config.encrypted_api_key = encrypt_data(config_data.api_key)
    config.endpoint = config_data.endpoint
    config.model_name = config_data.model_name
    config.is_active = config_data.is_active
    
    # 处理参数
    if config_data.parameters:
        parameters = config_data.parameters.copy()
        if config_data.secret_key:
            parameters["secret_key"] = encrypt_data(config_data.secret_key)
        config.parameters = parameters if parameters else None
    elif config_data.secret_key:
        # 只更新secret_key
        parameters = config.parameters or {}
        parameters["secret_key"] = encrypt_data(config_data.secret_key)
        config.parameters = parameters
    
    db.commit()
    db.refresh(config)
    
    return config

@router.delete("/models/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_model_config(
    config_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """删除模型配置（仅管理员）"""
    config = db.query(ModelConfig).filter(ModelConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    db.delete(config)
    db.commit()
    return None

@router.get("/models/{config_id}", response_model=ModelConfigResponse)
def get_model_config(
    config_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个模型配置"""
    config = db.query(ModelConfig).filter(ModelConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="配置不存在"
        )
    
    # 普通用户只能查看激活的配置
    if current_user.role != UserRole.admin and not config.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此配置"
        )
    
    return config

