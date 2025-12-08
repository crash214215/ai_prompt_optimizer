from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional
from app.models import Template, User

class TemplateService:
    """模板管理服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_templates(self, user: User, category: Optional[str] = None, public_only: bool = False) -> List[Template]:
        """获取模板列表"""
        query = self.db.query(Template)
        
        if public_only:
            query = query.filter(Template.is_public == True)
        else:
            # 用户可以看到公开模板和自己的模板
            query = query.filter(
                (Template.is_public == True) | (Template.created_by == user.id)
            )
        
        if category:
            query = query.filter(Template.category == category)
        
        return query.all()
    
    def get_template(self, template_id: int, user: User) -> Optional[Template]:
        """获取单个模板"""
        template = self.db.query(Template).filter(Template.id == template_id).first()
        if not template:
            return None
        
        # 检查权限：公开模板或用户自己的模板
        if template.is_public or template.created_by == user.id:
            return template
        
        return None
    
    def create_template(self, user: User, template_data: dict) -> Template:
        """创建模板"""
        template = Template(
            name=template_data["name"],
            category=template_data.get("category"),
            description=template_data.get("description"),
            content=template_data["content"],
            is_public=template_data.get("is_public", False),
            created_by=user.id
        )
        try:
            self.db.add(template)
            self.db.commit()
            self.db.refresh(template)
            return template
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def update_template(self, user: User, template_id: int, template_data: dict) -> Optional[Template]:
        """更新模板（仅创建者可修改）"""
        template = self.db.query(Template).filter(Template.id == template_id).first()
        if not template:
            return None

        if template.created_by != user.id:
            return None

        for field in ["name", "category", "description", "content", "is_public"]:
            if field in template_data and template_data[field] is not None:
                setattr(template, field, template_data[field])

        try:
            self.db.commit()
            self.db.refresh(template)
            return template
        except SQLAlchemyError:
            self.db.rollback()
            raise

    def delete_template(self, user: User, template_id: int) -> bool:
        """删除模板（仅创建者可删除）"""
        template = self.db.query(Template).filter(Template.id == template_id).first()
        if not template:
            return False

        if template.created_by != user.id:
            return False

        try:
            self.db.delete(template)
            self.db.commit()
            return True
        except SQLAlchemyError:
            self.db.rollback()
            raise

