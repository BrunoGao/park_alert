"""
API Tests for Backend
"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

# Create test client
client = TestClient(app)


def setup_module():
    """Setup test database"""
    Base.metadata.create_all(bind=engine)


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_ingest_event():
    """Test event ingestion"""
    event_data = {
        "event_id": "test-event-001",
        "event_type": "SMOKING",
        "source_device_id": "test-device-001",
        "timestamp": "2025-11-21T10:00:00Z",
        "location": {
            "lat": 22.544,
            "lng": 114.032,
            "area_name": "测试区域"
        },
        "confidence": 0.85,
        "raw_data": {
            "model": "yolov8n",
            "labels": ["person", "cigarette"]
        },
        "media": {
            "snapshot_url": "/snapshots/test-001.jpg"
        },
        "extra": {
            "test": True
        }
    }

    response = client.post("/api/events/ingest", json=event_data)
    assert response.status_code == 201
    data = response.json()
    assert data["event_id"] == "test-event-001"
    assert data["event_type"] == "SMOKING"


def test_duplicate_event():
    """Test duplicate event rejection"""
    event_data = {
        "event_id": "test-event-002",
        "event_type": "FALL",
        "source_device_id": "test-device-001",
        "confidence": 0.9
    }

    # First submission should succeed
    response = client.post("/api/events/ingest", json=event_data)
    assert response.status_code == 201

    # Second submission should fail
    response = client.post("/api/events/ingest", json=event_data)
    assert response.status_code == 409


def test_list_events():
    """Test event listing"""
    response = client.get("/api/events")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "events" in data
    assert isinstance(data["events"], list)


def test_list_events_with_filters():
    """Test event listing with filters"""
    # Filter by type
    response = client.get("/api/events?event_type=SMOKING")
    assert response.status_code == 200
    data = response.json()
    for event in data["events"]:
        assert event["event_type"] == "SMOKING"

    # Filter by status
    response = client.get("/api/events?status=NEW")
    assert response.status_code == 200


def test_get_single_event():
    """Test getting a single event"""
    response = client.get("/api/events/test-event-001")
    assert response.status_code == 200
    data = response.json()
    assert data["event_id"] == "test-event-001"


def test_get_nonexistent_event():
    """Test getting a non-existent event"""
    response = client.get("/api/events/nonexistent")
    assert response.status_code == 404


def test_update_event():
    """Test updating event status"""
    update_data = {
        "status": "CONFIRMED",
        "handled_by": "admin",
        "handling_notes": "已确认，派人处理"
    }

    response = client.patch("/api/events/test-event-001", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "CONFIRMED"


def test_stats_summary():
    """Test statistics summary endpoint"""
    response = client.get("/api/stats/summary?days=7")
    assert response.status_code == 200
    data = response.json()
    assert "total_events" in data
    assert "events_by_type" in data
    assert "events_by_status" in data
    assert "time_range" in data


def test_heatmap():
    """Test heatmap endpoint"""
    response = client.get("/api/stats/heatmap?days=7")
    assert response.status_code == 200
    data = response.json()
    assert "points" in data
    assert isinstance(data["points"], list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
