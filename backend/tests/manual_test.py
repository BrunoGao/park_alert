"""
Manual API Testing Script
Run backend first with: uvicorn app.main:app --reload
"""
import requests
import json
from datetime import datetime, timedelta
import uuid


BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def create_sample_event(event_type="SMOKING", area="3号入口"):
    """Create a sample event"""
    event_id = str(uuid.uuid4())
    event = {
        "event_id": event_id,
        "event_type": event_type,
        "source_device_id": "robot-001",
        "timestamp": datetime.utcnow().isoformat() + 'Z',
        "location": {
            "lat": 22.544 + (hash(event_id) % 100) * 0.0001,
            "lng": 114.032 + (hash(event_id) % 100) * 0.0001,
            "area_name": area
        },
        "confidence": 0.75 + (hash(event_id) % 25) * 0.01,
        "raw_data": {
            "model": "yolov8n",
            "labels": ["person"]
        },
        "media": {
            "snapshot_url": f"/snapshots/{event_id}.jpg"
        },
        "extra": {}
    }
    return event


def test_ingest_events():
    """Test ingesting multiple events"""
    print("\n=== Testing Event Ingestion ===")

    event_types = ["SMOKING", "FALL", "TRASH", "SMOKING", "FALL"]
    areas = ["3号入口", "中心广场", "停车场", "4号入口", "东侧步道"]

    for event_type, area in zip(event_types, areas):
        event = create_sample_event(event_type, area)
        response = requests.post(f"{BASE_URL}/api/events/ingest", json=event)

        if response.status_code == 201:
            print(f"✓ Created {event_type} event at {area}")
        else:
            print(f"✗ Failed to create {event_type} event: {response.status_code}")
            print(f"  Response: {response.text}")


def test_list_events():
    """Test listing events"""
    print("\n=== Testing Event Listing ===")

    # Get all events
    response = requests.get(f"{BASE_URL}/api/events")
    if response.status_code == 200:
        data = response.json()
        print(f"Total events: {data['total']}")
        print(f"Returned: {len(data['events'])} events")

        for event in data['events'][:3]:  # Show first 3
            print(f"  - {event['event_type']} at {event['location']['area_name']} "
                  f"({event['timestamp']})")
    else:
        print(f"✗ Failed: {response.status_code}")


def test_filter_events():
    """Test filtering events"""
    print("\n=== Testing Event Filtering ===")

    # Filter by type
    response = requests.get(f"{BASE_URL}/api/events?event_type=SMOKING")
    if response.status_code == 200:
        data = response.json()
        print(f"SMOKING events: {data['total']}")

    # Filter by status
    response = requests.get(f"{BASE_URL}/api/events?status=NEW")
    if response.status_code == 200:
        data = response.json()
        print(f"NEW events: {data['total']}")


def test_update_event():
    """Test updating event status"""
    print("\n=== Testing Event Update ===")

    # Get first event
    response = requests.get(f"{BASE_URL}/api/events?page_size=1")
    if response.status_code == 200:
        data = response.json()
        if data['events']:
            event_id = data['events'][0]['event_id']

            # Update it
            update_data = {
                "status": "CONFIRMED",
                "handled_by": "test_admin",
                "handling_notes": "测试确认"
            }

            response = requests.patch(
                f"{BASE_URL}/api/events/{event_id}",
                json=update_data
            )

            if response.status_code == 200:
                print(f"✓ Updated event {event_id}")
                print(f"  New status: {response.json()['status']}")
            else:
                print(f"✗ Failed to update: {response.status_code}")


def test_statistics():
    """Test statistics endpoints"""
    print("\n=== Testing Statistics ===")

    # Summary
    response = requests.get(f"{BASE_URL}/api/stats/summary?days=7")
    if response.status_code == 200:
        data = response.json()
        print(f"Total events (7 days): {data['total_events']}")
        print("Events by type:")
        for item in data['events_by_type']:
            print(f"  - {item['event_type']}: {item['count']}")
        print("Events by status:")
        for status, count in data['events_by_status'].items():
            print(f"  - {status}: {count}")

    # Heatmap
    response = requests.get(f"{BASE_URL}/api/stats/heatmap?days=7")
    if response.status_code == 200:
        data = response.json()
        print(f"\nHeatmap points: {len(data['points'])}")
        for point in data['points'][:3]:  # Show first 3
            print(f"  - {point['area_name']}: {point['count']} events")


def main():
    """Run all tests"""
    print("=" * 60)
    print("Backend API Manual Test")
    print("=" * 60)

    # Test health
    if not test_health():
        print("\n✗ Backend not running! Start it with:")
        print("  cd backend && uvicorn app.main:app --reload")
        return

    # Run tests
    test_ingest_events()
    test_list_events()
    test_filter_events()
    test_update_event()
    test_statistics()

    print("\n" + "=" * 60)
    print("Tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
