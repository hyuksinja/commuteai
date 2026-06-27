"""
SQLAlchemy ORM models.

These map 1:1 onto database/schema.sql. The SQL file is the source of truth
for production migrations; these models are what the application code reads
and writes through. If you add a column to one, add it to the other.
"""
import enum
import uuid

from sqlalchemy import (
    Boolean, Column, Date, DateTime, Enum, Float, ForeignKey, Integer,
    String, Text, Time, UniqueConstraint, func,
)
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.db.database import Base


class TransportMode(str, enum.Enum):
    car = "car"
    bike = "bike"
    metro = "metro"
    bus = "bus"
    walk = "walk"
    mixed = "mixed"


class NotificationType(str, enum.Enum):
    departure_alert = "departure_alert"
    traffic_surge = "traffic_surge"
    traffic_easing = "traffic_easing"
    holiday_notice = "holiday_notice"
    weekly_summary = "weekly_summary"
    system = "system"


class NotificationChannel(str, enum.Enum):
    push = "push"
    email = "email"
    sms = "sms"
    in_app = "in_app"


def gen_uuid():
    return uuid.uuid4()


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    phone_number = Column(String(20))
    home_address = Column(String(255))
    home_lat = Column(Float)
    home_lng = Column(Float)
    office_address = Column(String(255))
    office_lat = Column(Float)
    office_lng = Column(Float)
    preferred_mode = Column(Enum(TransportMode, name="transport_mode"), nullable=False, default=TransportMode.car)
    default_arrival_time = Column(Time, nullable=False)
    units = Column(String(8), nullable=False, default="km")
    notif_departure = Column(Boolean, nullable=False, default=True)
    notif_surge = Column(Boolean, nullable=False, default=True)
    notif_weekly = Column(Boolean, nullable=False, default=False)
    is_active = Column(Boolean, nullable=False, default=True)
    company_id = Column(UUID(as_uuid=True), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    commutes = relationship("Commute", back_populates="user", cascade="all, delete-orphan")
    predictions = relationship("Prediction", back_populates="user", cascade="all, delete-orphan")
    forecasts = relationship("Forecast", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class Commute(Base):
    __tablename__ = "commutes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    label = Column(String(120))
    origin_address = Column(String(255), nullable=False)
    origin_lat = Column(Float, nullable=False)
    origin_lng = Column(Float, nullable=False)
    destination_address = Column(String(255), nullable=False)
    destination_lat = Column(Float, nullable=False)
    destination_lng = Column(Float, nullable=False)
    transport_mode = Column(Enum(TransportMode, name="transport_mode"), nullable=False, default=TransportMode.car)
    desired_arrival_time = Column(Time, nullable=False)
    distance_km = Column(Float)
    is_default = Column(Boolean, nullable=False, default=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="commutes")
    traffic_samples = relationship("TrafficData", back_populates="commute")


class TrafficData(Base):
    __tablename__ = "traffic_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    commute_id = Column(UUID(as_uuid=True), ForeignKey("commutes.id", ondelete="SET NULL"), index=True)
    origin_lat = Column(Float, nullable=False)
    origin_lng = Column(Float, nullable=False)
    destination_lat = Column(Float, nullable=False)
    destination_lng = Column(Float, nullable=False)
    transport_mode = Column(Enum(TransportMode, name="transport_mode"), nullable=False)
    distance_meters = Column(Integer, nullable=False)
    duration_seconds = Column(Integer, nullable=False)
    duration_in_traffic_seconds = Column(Integer, nullable=False)
    weather_condition = Column(String(40))
    temperature_celsius = Column(Float)
    is_holiday = Column(Boolean, nullable=False, default=False)
    is_special_event = Column(Boolean, nullable=False, default=False)
    source = Column(String(30), nullable=False, default="google_maps")
    collected_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    commute = relationship("Commute", back_populates="traffic_samples")


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    commute_id = Column(UUID(as_uuid=True), ForeignKey("commutes.id", ondelete="SET NULL"))
    requested_departure = Column(DateTime(timezone=True), nullable=False)
    predicted_duration_min = Column(Float, nullable=False)
    predicted_distance_km = Column(Float)
    model_version = Column(String(40), nullable=False)
    confidence_score = Column(Float)
    features_json = Column(JSONB)
    actual_duration_min = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="predictions")


class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    commute_id = Column(UUID(as_uuid=True), ForeignKey("commutes.id", ondelete="SET NULL"))
    desired_arrival_time = Column(DateTime(timezone=True), nullable=False)
    horizon_minutes = Column(Integer, nullable=False)
    forecasted_duration_min = Column(Float, nullable=False)
    recommended_departure = Column(DateTime(timezone=True))
    recommended_duration_min = Column(Float)
    time_saved_min = Column(Float)
    confidence_score = Column(Float)
    model_version = Column(String(40), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="forecasts")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    commute_id = Column(UUID(as_uuid=True), ForeignKey("commutes.id", ondelete="SET NULL"))
    type = Column(Enum(NotificationType, name="notification_type"), nullable=False)
    channel = Column(Enum(NotificationChannel, name="notification_channel"), nullable=False, default=NotificationChannel.in_app)
    title = Column(String(150), nullable=False)
    message = Column(String(500), nullable=False)
    is_read = Column(Boolean, nullable=False, default=False)
    scheduled_for = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")


class Analytics(Base):
    __tablename__ = "analytics"
    __table_args__ = (UniqueConstraint("user_id", "commute_id", "period_date", name="uq_analytics_user_commute_date"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    commute_id = Column(UUID(as_uuid=True), ForeignKey("commutes.id", ondelete="SET NULL"))
    period_date = Column(Date, nullable=False)
    trips_count = Column(Integer, nullable=False, default=0)
    avg_duration_min = Column(Float)
    avg_optimized_duration_min = Column(Float)
    minutes_saved = Column(Float, nullable=False, default=0)
    on_time_rate = Column(Float)
    dominant_mode = Column(Enum(TransportMode, name="transport_mode"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DocumentEmbedding(Base):
    __tablename__ = "document_embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=gen_uuid)
    source = Column(String(255), nullable=False)
    text = Column(Text, nullable=False)
    metadata_json = Column("metadata", JSONB)
    embedding = Column(Vector(1536), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
