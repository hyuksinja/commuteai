from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import Prediction, User
from app.schemas.history import HistoryItem, HistoryResponse

router = APIRouter(tags=["history"])


@router.get("/history", response_model=HistoryResponse)
def history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    base_query = db.query(Prediction).filter(Prediction.user_id == current_user.id)
    total = base_query.count()
    rows = (
        base_query.order_by(Prediction.created_at.desc())
        .offset(offset).limit(limit).all()
    )
    return HistoryResponse(
        total=total, limit=limit, offset=offset,
        items=[HistoryItem.model_validate(r) for r in rows],
    )
