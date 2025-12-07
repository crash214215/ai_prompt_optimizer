from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import desc
from app.models import History, User

class HistoryService:
    """历史记录服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_histories(
        self,
        user: User,
        page: int = 1,
        page_size: int = 20,
        tags: Optional[str] = None
    ) -> tuple[List[History], int]:
        """获取历史记录列表"""
        query = self.db.query(History).filter(History.user_id == user.id)
        
        if tags:
            query = query.filter(History.tags.contains(tags))
        
        total = query.count()
        
        histories = query.order_by(desc(History.created_at)).offset(
            (page - 1) * page_size
        ).limit(page_size).all()
        
        return histories, total
    
    def get_history(self, history_id: int, user: User) -> Optional[History]:
        """获取单个历史记录"""
        history = self.db.query(History).filter(
            History.id == history_id,
            History.user_id == user.id
        ).first()
        return history

