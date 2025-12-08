from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from app.models import Template, ModelConfig, History, User
from app.encryption import decrypt_data
from utils.ai_providers import create_provider
import logging

logger = logging.getLogger(__name__)

class OptimizerService:
    """提示词优化服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def optimize(
        self,
        user: User,
        input_text: str,
        template_id: Optional[int] = None,
        model_config_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """优化提示词"""
        # 加载模板
        template = None
        template_content = None
        if template_id:
            template = self.db.query(Template).filter(
                Template.id == template_id,
                (Template.is_public == True) | (Template.created_by == user.id)
            ).first()
            if template:
                template_content = {
                    "description": template.description or "",
                    "structure": template.content or ""
                }
        
        # 如果没有指定模板，使用默认模板
        if not template_content:
            template_content = {
                "description": "通用提示词优化模板",
                "structure": "需求描述、上下文信息、输出要求、约束条件"
            }
        
        # 加载模型配置（所有用户共享，但只能使用激活的配置）
        model_config = None
        if model_config_id:
            model_config = self.db.query(ModelConfig).filter(
                ModelConfig.id == model_config_id,
                ModelConfig.is_active == True
            ).first()
        
        if not model_config:
            raise ValueError("未找到有效的模型配置")
        
        # 解密API密钥
        try:
            api_key = decrypt_data(model_config.encrypted_api_key)
        except Exception as e:
            logger.error(f"解密API密钥失败: {str(e)}")
            raise ValueError("模型配置的API密钥无效")
        
        # 处理参数，如果有加密的secret_key需要解密
        provider_kwargs = {}
        if model_config.parameters:
            provider_kwargs = model_config.parameters.copy()
            if "secret_key" in provider_kwargs:
                provider_kwargs["secret_key"] = decrypt_data(provider_kwargs["secret_key"])
        
        # 创建模型提供者
        provider = create_provider(
            provider_type=model_config.provider,
            api_key=api_key,
            model_name=model_config.model_name,
            **provider_kwargs
        )
        
        # 调用AI优化
        try:
            optimized_prompt = provider.optimize_prompt(input_text, template_content)
        except Exception as e:
            logger.error(f"AI优化失败: {str(e)}")
            raise Exception(f"优化失败: {str(e)}")
        
        # 保存历史记录
        history = History(
            user_id=user.id,
            input_text=input_text,
            optimized_prompt=optimized_prompt,
            model_config_id=model_config.id if model_config else None,
            template_id=template.id if template else None
        )
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        
        return {
            "optimized_prompt": optimized_prompt,
            "template_id": template.id if template else None,
            "model_config_id": model_config.id if model_config else None,
            "history_id": history.id
        }

