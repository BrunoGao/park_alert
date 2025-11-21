"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any, List
from datetime import datetime
from app.models import EventType, EventStatus


# Location schema
class LocationBase(BaseModel):
    """Location information"""
    lat: Optional[float] = None
    lng: Optional[float] = None
    area_name: Optional[str] = None
    map_x: Optional[int] = None
    map_y: Optional[int] = None


# Media schema
class MediaBase(BaseModel):
    """Media URLs"""
    snapshot_url: Optional[str] = None
    clip_url: Optional[str] = None


# Event schemas
class EventBase(BaseModel):
    """Base event schema"""
    event_type: EventType
    source_device_id: str
    confidence: float = Field(ge=0.0, le=1.0)
    location: Optional[LocationBase] = None
    raw_data: Optional[Dict[str, Any]] = None
    media: Optional[MediaBase] = None
    extra: Optional[Dict[str, Any]] = None


class EventCreate(EventBase):
    """Schema for creating a new event"""
    event_id: str
    timestamp: Optional[datetime] = None


class EventUpdate(BaseModel):
    """Schema for updating an event"""
    status: Optional[EventStatus] = None
    handled_by: Optional[str] = None
    handling_notes: Optional[str] = None


class EventInDB(EventBase):
    """Event schema as stored in database"""
    event_id: str
    timestamp: datetime
    status: EventStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    handled_by: Optional[str] = None
    handled_at: Optional[datetime] = None
    handling_notes: Optional[str] = None

    # Flattened location fields
    lat: Optional[float] = None
    lng: Optional[float] = None
    area_name: Optional[str] = None
    map_x: Optional[int] = None
    map_y: Optional[int] = None

    # Flattened media fields
    snapshot_url: Optional[str] = None
    clip_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class EventResponse(BaseModel):
    """Response schema for a single event"""
    event_id: str
    event_type: EventType
    source_device_id: str
    timestamp: datetime
    location: LocationBase
    confidence: float
    status: EventStatus
    raw_data: Optional[Dict[str, Any]] = None
    media: MediaBase
    extra: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    @classmethod
    def from_db_event(cls, event: Any) -> "EventResponse":
        """Convert database event to response schema"""
        return cls(
            event_id=event.event_id,
            event_type=event.event_type,
            source_device_id=event.source_device_id,
            timestamp=event.timestamp,
            location=LocationBase(
                lat=event.lat,
                lng=event.lng,
                area_name=event.area_name,
                map_x=event.map_x,
                map_y=event.map_y
            ),
            confidence=event.confidence,
            status=event.status,
            raw_data=event.raw_data,
            media=MediaBase(
                snapshot_url=event.snapshot_url,
                clip_url=event.clip_url
            ),
            extra=event.extra,
            created_at=event.created_at,
            updated_at=event.updated_at
        )


class EventListResponse(BaseModel):
    """Response schema for event list"""
    total: int
    page: int
    page_size: int
    events: List[EventResponse]


# Stats schemas
class EventCountByType(BaseModel):
    """Event count grouped by type"""
    event_type: EventType
    count: int


class StatsSummaryResponse(BaseModel):
    """Statistics summary response"""
    total_events: int
    events_by_type: List[EventCountByType]
    events_by_status: Dict[str, int]
    time_range: Dict[str, datetime]


class HeatmapPoint(BaseModel):
    """Heatmap data point"""
    lat: float
    lng: float
    count: int
    area_name: Optional[str] = None


class HeatmapResponse(BaseModel):
    """Heatmap response"""
    points: List[HeatmapPoint]
