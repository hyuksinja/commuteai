from enum import Enum

from pydantic import BaseModel, Field


class TransportModeEnum(str, Enum):
    car = "car"
    bike = "bike"
    metro = "metro"
    bus = "bus"
    walk = "walk"
    mixed = "mixed"


class LatLng(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)


class Place(BaseModel):
    """An origin/destination — either a free-text address or explicit coordinates.
    The Google Maps service will geocode the address if coordinates are absent."""
    address: str | None = None
    lat: float | None = None
    lng: float | None = None
