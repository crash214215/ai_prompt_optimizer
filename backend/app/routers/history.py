from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..auth import get_current_user
from ..models import User
from ..schemas import HistoryResponse, HistoryListResponse
import sys
from pathlib import Path

# 添加backend目录到Python路径，以便导入services模块
_backend_path = Path(__file__).parent.parent.parent
if str(_backend_path) not in sys.path:
    sys.path.insert(0, str(_backend_path))

# 现在可以导入services模块
from services.history_service import HistoryService  # type: ignore

router = APIRouter(prefix="/api/history", tags=["历史记录"])

@router.get("", response_model=HistoryListResponse)
def get_histories(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    tags: Optional[str] = Query(None, description="标签筛选"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取历史记录列表"""
    
    service = HistoryService(db)
    histories, total = service.get_histories(
        user=current_user,
        page=page,
        page_size=page_size,
        tags=tags
    )
    
    return HistoryListResponse(
        items=[HistoryResponse.model_validate(h) for h in histories],
        total=total,
        page=page,
        page_size=page_size
    )

@router.get("/{history_id}", response_model=HistoryResponse)
def get_history(
    history_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个历史记录"""
    
    service = HistoryService(db)
    history = service.get_history(history_id, current_user)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="历史记录不存在"
        )
    return HistoryResponse.model_validate(history)

