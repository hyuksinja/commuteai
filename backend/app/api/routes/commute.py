from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.db.models import Commute, User
from app.schemas.commute import CommuteOut, SaveCommuteRequest
from app.utils.geo import haversine_km

router = APIRouter(tags=["commute"])


@router.post("/save-commute", response_model=CommuteOut, status_code=status.HTTP_201_CREATED)
def save_commute(
    payload: SaveCommuteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    distance_km = haversine_km(
        payload.origin_lat, payload.origin_lng, payload.destination_lat, payload.destination_lng
    ) * 1.32

    if payload.is_default:
        db.query(Commute).filter(Commute.user_id == current_user.id).update({"is_default": False})

    commute = Commute(
        user_id=current_user.id,
        label=payload.label,
        origin_address=payload.origin_address,
        origin_lat=payload.origin_lat,
        origin_lng=payload.origin_lng,
        destination_address=payload.destination_address,
        destination_lat=payload.destination_lat,
        destination_lng=payload.destination_lng,
        transport_mode=payload.transport_mode.value,
        desired_arrival_time=payload.desired_arrival_time,
        distance_km=round(distance_km, 2),
        is_default=payload.is_default,
    )
    db.add(commute)
    db.commit()
    db.refresh(commute)
    return commute
