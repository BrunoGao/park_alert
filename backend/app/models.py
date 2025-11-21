"""
Database models
"""
from sqlalchemy import Column, String, Float, Integer, DateTime, Enum, JSON, Text
from sqlalchemy.sql import func
from app.database import Base
import enum


class EventType(str, enum.Enum):
    """Event type enumeration"""
    SMOKING = "SMOKING"
    FALL = "FALL"
    SMOKE = "SMOKE"
    FIRE = "FIRE"
    TRASH = "TRASH"
    FIGHT = "FIGHT"


class EventStatus(str, enum.Enum):
    """Event status enumeration"""
    NEW = "NEW"
    CONFIRMED = "CONFIRMED"
    DISMISSED = "DISMISSED"
    HANDLED = "HANDLED"


class Event(Base):
    """Event model - represents a detection event"""

    __tablename__ = "events"

    # Primary key
    event_id = Column(String(36), primary_key=True, index=True)

    # Event information
    event_type = Column(Enum(EventType), nullable=False, index=True)
    source_device_id = Column(String(100), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True, server_default=func.now())

    # Location information
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    area_name = Column(String(200), nullable=True, index=True)
    map_x = Column(Integer, nullable=True)
    map_y = Column(Integer, nullable=True)

    # Detection metadata
    confidence = Column(Float, nullable=False)
    status = Column(Enum(EventStatus), nullable=False, default=EventStatus.NEW, index=True)

    # Raw detection data (JSON)
    raw_data = Column(JSON, nullable=True)

    # Media URLs
    snapshot_url = Column(String(500), nullable=True)
    clip_url = Column(String(500), nullable=True)

    # Extra information (JSON)
    extra = Column(JSON, nullable=True)

    # Audit fields
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Optional: handling information
    handled_by = Column(String(100), nullable=True)
    handled_at = Column(DateTime(timezone=True), nullable=True)
    handling_notes = Column(Text, nullable=True)

    def __repr__(self):
        return f"<Event {self.event_id} - {self.event_type} @ {self.timestamp}>"
