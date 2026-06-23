from datetime import time

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import TransportModeEnum


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    home_address: str | None = None
    home_lat: float | None = None
    home_lng: float | None = None
    office_address: str | None = None
    office_lat: float | None = None
    office_lng: float | None = None
    preferred_mode: TransportModeEnum = TransportModeEnum.car
    default_arrival_time: time = time(9, 0)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user_id: str
