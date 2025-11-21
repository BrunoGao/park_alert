"""
Event Builder Module
Converts detection results into standardized event structures
"""
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from loguru import logger
from src.detector import Detection


class EventBuilder:
    """Build standardized event objects from detection results"""

    def __init__(self, device_config: dict):
        """
        Initialize event builder

        Args:
            device_config: Device configuration dict
        """
        self.device_id = device_config.get('id', 'unknown')
        self.device_name = device_config.get('name', 'Unknown Device')
        self.location = device_config.get('location', {})

    def build_trash_event(
        self,
        detections: List[Detection],
        snapshot_path: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Build trash detection event

        Args:
            detections: List of detections (should contain trash-related items)
            snapshot_path: Path to saved snapshot image

        Returns:
            Event dict or None if no trash detected
        """
        # Look for trash-related items
        # In COCO dataset, we can use backpack, suitcase, bottle, etc. as proxies
        trash_items = ['backpack', 'suitcase', 'bottle', 'cup', 'handbag']

        trash_detections = [d for d in detections if d.label in trash_items]

        if not trash_detections:
            return None

        # Use highest confidence detection
        best_detection = max(trash_detections, key=lambda d: d.confidence)

        return self._build_event(
            event_type="TRASH",
            confidence=best_detection.confidence,
            detections=trash_detections,
            snapshot_path=snapshot_path,
            extra={
                "detected_items": [d.label for d in trash_detections],
                "item_count": len(trash_detections)
            }
        )

    def build_fall_event(
        self,
        fall_data: Dict[str, Any],
        snapshot_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Build fall detection event

        Args:
            fall_data: Fall detection data from FallDetector
            snapshot_path: Path to saved snapshot image

        Returns:
            Event dict
        """
        return self._build_event(
            event_type="FALL",
            confidence=fall_data.get('confidence', 0.8),
            detections=[],
            snapshot_path=snapshot_path,
            extra={
                "person_id": fall_data.get('person_id'),
                "aspect_ratio": fall_data.get('aspect_ratio'),
                "height_ratio": fall_data.get('height_ratio'),
                "frame_number": fall_data.get('frame_number'),
                "rule": "FALL_DETECTED"
            }
        )

    def build_smoking_event(
        self,
        smoking_data: Dict[str, Any],
        snapshot_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Build smoking detection event

        Args:
            smoking_data: Smoking detection data
            snapshot_path: Path to saved snapshot image

        Returns:
            Event dict
        """
        return self._build_event(
            event_type="SMOKING",
            confidence=smoking_data.get('confidence', 0.7),
            detections=[],
            snapshot_path=snapshot_path,
            extra={
                "person_id": smoking_data.get('person_id'),
                "rule": "SMOKING_HAND_NEAR_MOUTH"
            }
        )

    def build_fire_smoke_event(
        self,
        detections: List[Detection],
        event_type: str,
        snapshot_path: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Build fire or smoke detection event

        Note: Standard COCO doesn't include fire/smoke classes.
        This is a placeholder for custom-trained models.

        Args:
            detections: List of detections
            event_type: "FIRE" or "SMOKE"
            snapshot_path: Path to saved snapshot image

        Returns:
            Event dict or None
        """
        # Placeholder: Would need custom model trained on fire/smoke
        # For now, we can simulate detection based on color analysis
        # or use a specialized fire detection model

        return None

    def build_fight_event(
        self,
        fight_data: Dict[str, Any],
        snapshot_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Build fight detection event

        Args:
            fight_data: Fight detection data
            snapshot_path: Path to saved snapshot image

        Returns:
            Event dict
        """
        return self._build_event(
            event_type="FIGHT",
            confidence=fight_data.get('confidence', 0.6),
            detections=[],
            snapshot_path=snapshot_path,
            extra={
                "person_count": fight_data.get('person_count', 2),
                "rule": "PROXIMITY_MOTION_DETECTED"
            }
        )

    def _build_event(
        self,
        event_type: str,
        confidence: float,
        detections: List[Detection],
        snapshot_path: Optional[str] = None,
        extra: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Build standardized event structure

        Args:
            event_type: Type of event (SMOKING, FALL, etc.)
            confidence: Confidence score (0-1)
            detections: List of Detection objects
            snapshot_path: Path to snapshot image
            extra: Extra information dict

        Returns:
            Standardized event dict
        """
        event_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat() + 'Z'

        # Build raw_data from detections
        raw_data = {
            "model": "yolov8n",
            "labels": [d.label for d in detections],
            "boxes": [
                {
                    "label": d.label,
                    "x1": int(d.box[0]),
                    "y1": int(d.box[1]),
                    "x2": int(d.box[2]),
                    "y2": int(d.box[3]),
                    "score": float(d.confidence)
                }
                for d in detections
            ]
        }

        # Build media section
        media = {}
        if snapshot_path:
            # In production, this would be uploaded to storage and return URL
            media["snapshot_url"] = snapshot_path
            media["clip_url"] = None

        # Build event
        event = {
            "event_id": event_id,
            "event_type": event_type,
            "source_device_id": self.device_id,
            "timestamp": timestamp,
            "location": {
                "lat": self.location.get('lat'),
                "lng": self.location.get('lng'),
                "area_name": self.location.get('area_name'),
                "map_x": None,
                "map_y": None
            },
            "confidence": float(confidence),
            "raw_data": raw_data,
            "media": media,
            "extra": extra or {}
        }

        return event

    def should_trigger_event(
        self,
        event_type: str,
        confidence: float,
        last_event_time: Optional[datetime] = None,
        cooldown_seconds: int = 10
    ) -> bool:
        """
        Determine if an event should be triggered

        Implements cooldown logic to avoid duplicate events

        Args:
            event_type: Type of event
            confidence: Detection confidence
            last_event_time: Time of last event of this type
            cooldown_seconds: Minimum seconds between events

        Returns:
            True if event should be triggered
        """
        # Check confidence threshold (could be configurable per event type)
        min_confidence = {
            "TRASH": 0.5,
            "FALL": 0.7,
            "SMOKING": 0.6,
            "FIRE": 0.8,
            "SMOKE": 0.7,
            "FIGHT": 0.5
        }

        if confidence < min_confidence.get(event_type, 0.5):
            return False

        # Check cooldown
        if last_event_time:
            time_since_last = (datetime.utcnow() - last_event_time).total_seconds()
            if time_since_last < cooldown_seconds:
                return False

        return True
