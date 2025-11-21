"""
Event routes - handles event ingestion and queries
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models import Event, EventType, EventStatus
from app.schemas import (
    EventCreate,
    EventResponse,
    EventListResponse,
    EventUpdate
)

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("/ingest", response_model=EventResponse, status_code=201)
async def ingest_event(
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    """
    Ingest a new event from edge AI service

    Args:
        event_data: Event data from edge service
        db: Database session

    Returns:
        Created event
    """
    # Check if event already exists
    existing = db.query(Event).filter(Event.event_id == event_data.event_id).first()
    if existing:
        raise HTTPException(status_code=409, detail="Event already exists")

    # Create event object
    event = Event(
        event_id=event_data.event_id,
        event_type=event_data.event_type,
        source_device_id=event_data.source_device_id,
        timestamp=event_data.timestamp or datetime.utcnow(),
        confidence=event_data.confidence,
        status=EventStatus.NEW,
        raw_data=event_data.raw_data,
        extra=event_data.extra
    )

    # Add location if provided
    if event_data.location:
        event.lat = event_data.location.lat
        event.lng = event_data.location.lng
        event.area_name = event_data.location.area_name
        event.map_x = event_data.location.map_x
        event.map_y = event_data.location.map_y

    # Add media if provided
    if event_data.media:
        event.snapshot_url = event_data.media.snapshot_url
        event.clip_url = event_data.media.clip_url

    # Save to database
    db.add(event)
    db.commit()
    db.refresh(event)

    return EventResponse.from_db_event(event)


@router.get("", response_model=EventListResponse)
async def list_events(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    event_type: Optional[EventType] = None,
    status: Optional[EventStatus] = None,
    time_from: Optional[datetime] = None,
    time_to: Optional[datetime] = None,
    area_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List events with filtering and pagination

    Args:
        page: Page number (1-indexed)
        page_size: Number of items per page
        event_type: Filter by event type
        status: Filter by event status
        time_from: Filter events after this time
        time_to: Filter events before this time
        area_name: Filter by area name
        db: Database session

    Returns:
        Paginated list of events
    """
    # Build query
    query = db.query(Event)

    # Apply filters
    if event_type:
        query = query.filter(Event.event_type == event_type)

    if status:
        query = query.filter(Event.status == status)

    if time_from:
        query = query.filter(Event.timestamp >= time_from)

    if time_to:
        query = query.filter(Event.timestamp <= time_to)

    if area_name:
        query = query.filter(Event.area_name.ilike(f"%{area_name}%"))

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    events = query.order_by(Event.timestamp.desc()).offset(offset).limit(page_size).all()

    # Convert to response schema
    event_responses = [EventResponse.from_db_event(event) for event in events]

    return EventListResponse(
        total=total,
        page=page,
        page_size=page_size,
        events=event_responses
    )


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a single event by ID

    Args:
        event_id: Event ID
        db: Database session

    Returns:
        Event details
    """
    event = db.query(Event).filter(Event.event_id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    return EventResponse.from_db_event(event)


@router.patch("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_update: EventUpdate,
    db: Session = Depends(get_db)
):
    """
    Update event status or handling information

    Args:
        event_id: Event ID
        event_update: Update data
        db: Database session

    Returns:
        Updated event
    """
    event = db.query(Event).filter(Event.event_id == event_id).first()

    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    # Update fields
    if event_update.status is not None:
        event.status = event_update.status

    if event_update.handled_by is not None:
        event.handled_by = event_update.handled_by
        event.handled_at = datetime.utcnow()

    if event_update.handling_notes is not None:
        event.handling_notes = event_update.handling_notes

    db.commit()
    db.refresh(event)

    return EventResponse.from_db_event(event)
