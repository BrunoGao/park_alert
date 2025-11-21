"""
Statistics routes - provides event statistics and analytics
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Event, EventType, EventStatus
from app.schemas import (
    StatsSummaryResponse,
    EventCountByType,
    HeatmapResponse,
    HeatmapPoint
)

router = APIRouter(prefix="/api/stats", tags=["statistics"])


@router.get("/summary", response_model=StatsSummaryResponse)
async def get_summary(
    days: int = Query(7, ge=1, le=90, description="Number of days to include"),
    db: Session = Depends(get_db)
):
    """
    Get summary statistics for the last N days

    Args:
        days: Number of days to look back
        db: Database session

    Returns:
        Statistics summary
    """
    # Calculate time range
    time_to = datetime.utcnow()
    time_from = time_to - timedelta(days=days)

    # Get total count
    total_query = db.query(func.count(Event.event_id)).filter(
        Event.timestamp >= time_from,
        Event.timestamp <= time_to
    )
    total_events = total_query.scalar()

    # Get count by type
    type_counts = db.query(
        Event.event_type,
        func.count(Event.event_id).label('count')
    ).filter(
        Event.timestamp >= time_from,
        Event.timestamp <= time_to
    ).group_by(Event.event_type).all()

    events_by_type = [
        EventCountByType(event_type=et, count=count)
        for et, count in type_counts
    ]

    # Get count by status
    status_counts = db.query(
        Event.status,
        func.count(Event.event_id).label('count')
    ).filter(
        Event.timestamp >= time_from,
        Event.timestamp <= time_to
    ).group_by(Event.status).all()

    events_by_status = {status.value: count for status, count in status_counts}

    return StatsSummaryResponse(
        total_events=total_events,
        events_by_type=events_by_type,
        events_by_status=events_by_status,
        time_range={
            "from": time_from,
            "to": time_to
        }
    )


@router.get("/heatmap", response_model=HeatmapResponse)
async def get_heatmap(
    days: int = Query(7, ge=1, le=90),
    event_type: Optional[EventType] = None,
    db: Session = Depends(get_db)
):
    """
    Get heatmap data for map visualization

    Args:
        days: Number of days to look back
        event_type: Optional filter by event type
        db: Database session

    Returns:
        Heatmap points with counts
    """
    # Calculate time range
    time_to = datetime.utcnow()
    time_from = time_to - timedelta(days=days)

    # Build query
    query = db.query(
        Event.lat,
        Event.lng,
        Event.area_name,
        func.count(Event.event_id).label('count')
    ).filter(
        Event.timestamp >= time_from,
        Event.timestamp <= time_to,
        Event.lat.isnot(None),
        Event.lng.isnot(None)
    )

    # Apply event type filter if specified
    if event_type:
        query = query.filter(Event.event_type == event_type)

    # Group by location
    results = query.group_by(
        Event.lat,
        Event.lng,
        Event.area_name
    ).all()

    # Convert to heatmap points
    points = [
        HeatmapPoint(
            lat=lat,
            lng=lng,
            count=count,
            area_name=area_name
        )
        for lat, lng, area_name, count in results
    ]

    return HeatmapResponse(points=points)
