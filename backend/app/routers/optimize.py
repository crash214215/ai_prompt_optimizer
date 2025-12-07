from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..auth import get_current_user
from ..models import User
from ..schemas import OptimizeRequest, OptimizeResponse
import sys
from pathlib import Path

# 添加backend目录到Python路径，以便导入services模块
_backend_path = Path(__file__).parent.parent.parent
if str(_backend_path) not in sys.path:
    sys.path.insert(0, str(_backend_path))

# 现在可以导入services模块
from services.optimizer import OptimizerService  # type: ignore

router = APIRouter(prefix="/api/optimize", tags=["优化"])

@router.post("", response_model=OptimizeResponse)
def optimize_prompt(
    request: OptimizeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """优化提示词"""
    try:
        service = OptimizerService(db)
        result = service.optimize(
            user=current_user,
            input_text=request.input_text,
            template_id=request.template_id,
            model_config_id=request.model_config_id
        )
        return OptimizeResponse(
            optimized_prompt=result["optimized_prompt"],
            template_id=result["template_id"],
            model_config_id=result["model_config_id"]
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"优化失败: {str(e)}"
        )

