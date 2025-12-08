from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..auth import get_current_user
from ..models import User
from ..schemas import TemplateResponse, TemplateCreate, TemplateUpdate
import sys
from pathlib import Path

# 添加backend目录到Python路径，以便导入services模块
_backend_path = Path(__file__).parent.parent.parent
if str(_backend_path) not in sys.path:
    sys.path.insert(0, str(_backend_path))

# 现在可以导入services模块
from services.template_service import TemplateService  # type: ignore

router = APIRouter(prefix="/api/templates", tags=["模板"])

@router.get("", response_model=List[TemplateResponse])
def get_templates(
    category: Optional[str] = Query(None, description="分类筛选"),
    public_only: bool = Query(False, description="仅公开模板"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取模板列表"""
    service = TemplateService(db)
    templates = service.get_templates(
        user=current_user,
        category=category,
        public_only=public_only
    )
    return templates

@router.get("/{template_id}", response_model=TemplateResponse)
def get_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个模板"""
    service = TemplateService(db)
    template = service.get_template(template_id, current_user)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在或无权限访问"
        )
    return template

@router.post("", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
def create_template(
    template_data: TemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建模板"""
    service = TemplateService(db)
    template = service.create_template(current_user, template_data.dict())
    return template

@router.put("/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: int,
    template_data: TemplateUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新模板（仅创建者）"""
    service = TemplateService(db)
    template = service.update_template(current_user, template_id, template_data.dict())
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在或无权限修改"
        )
    return template

@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除模板（仅创建者）"""
    service = TemplateService(db)
    ok = service.delete_template(current_user, template_id)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在或无权限删除"
        )
    return None

