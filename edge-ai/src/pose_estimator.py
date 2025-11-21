"""
Pose Estimator and Fall Detection Module
Implements simple fall detection based on bounding box analysis
"""
import numpy as np
from typing import List, Dict, Optional, Tuple
from collections import deque
from loguru import logger
from src.detector import Detection


class PersonTracker:
    """Track a single person across frames"""

    def __init__(self, person_id: int, initial_detection: Detection):
        """
        Initialize person tracker

        Args:
            person_id: Unique ID for this person
            initial_detection: First detection of this person
        """
        self.person_id = person_id
        self.detections_history = deque(maxlen=30)  # Keep last 30 frames
        self.detections_history.append(initial_detection)
        self.last_seen_frame = 0
        self.is_fallen = False
        self.fall_start_frame = None

    def update(self, detection: Detection, frame_num: int):
        """Update tracker with new detection"""
        self.detections_history.append(detection)
        self.last_seen_frame = frame_num

    def get_aspect_ratio(self) -> float:
        """
        Get aspect ratio (width/height) of latest bounding box

        Returns:
            Aspect ratio (higher values = more horizontal)
        """
        if not self.detections_history:
            return 1.0

        latest = self.detections_history[-1]
        x1, y1, x2, y2 = latest.box
        width = x2 - x1
        height = y2 - y1

        if height == 0:
            return 1.0

        return width / height

    def get_height_ratio(self, frame_height: int) -> float:
        """
        Get person height relative to frame height

        Args:
            frame_height: Height of the frame in pixels

        Returns:
            Height ratio (0-1)
        """
        if not self.detections_history:
            return 0.5

        latest = self.detections_history[-1]
        x1, y1, x2, y2 = latest.box
        height = y2 - y1

        return height / frame_height

    def get_vertical_position(self) -> float:
        """
        Get vertical position of person (0=top, 1=bottom)

        Returns:
            Normalized vertical position
        """
        if not self.detections_history:
            return 0.5

        latest = self.detections_history[-1]
        x1, y1, x2, y2 = latest.box
        center_y = (y1 + y2) / 2

        return center_y

    def has_significant_height_change(self, threshold: float = 0.3) -> bool:
        """
        Check if person's height changed significantly

        Args:
            threshold: Minimum relative change to consider significant

        Returns:
            True if height changed significantly
        """
        if len(self.detections_history) < 5:
            return False

        # Compare first and last detections in history
        first_det = self.detections_history[0]
        last_det = self.detections_history[-1]

        _, y1_first, _, y2_first = first_det.box
        _, y1_last, _, y2_last = last_det.box

        height_first = y2_first - y1_first
        height_last = y2_last - y1_last

        if height_first == 0:
            return False

        relative_change = abs(height_last - height_first) / height_first

        return relative_change > threshold


class FallDetector:
    """Fall detection using simple rule-based approach"""

    def __init__(self, config: dict):
        """
        Initialize fall detector

        Args:
            config: Fall detection configuration
        """
        self.config = config
        self.height_threshold = config.get('height_threshold', 0.3)
        self.duration_seconds = config.get('duration_seconds', 2)
        self.aspect_ratio_threshold = 1.5  # Width/Height > 1.5 suggests horizontal position

        self.trackers: Dict[int, PersonTracker] = {}
        self.next_person_id = 0
        self.frame_count = 0
        self.fps = 10  # Approximate FPS

        logger.info("Fall detector initialized")

    def update(self, detections: List[Detection], frame_height: int) -> List[Dict]:
        """
        Update fall detector with new detections

        Args:
            detections: List of person detections
            frame_height: Height of the frame

        Returns:
            List of fall events detected
        """
        self.frame_count += 1
        fall_events = []

        # Filter only person detections
        person_detections = [d for d in detections if d.label == 'person']

        # Match detections to existing trackers (simple nearest neighbor)
        matched_trackers = set()

        for detection in person_detections:
            # Find closest tracker
            best_tracker_id = None
            best_distance = float('inf')

            det_center = detection.get_center()

            for tracker_id, tracker in self.trackers.items():
                if len(tracker.detections_history) == 0:
                    continue

                last_det = tracker.detections_history[-1]
                last_center = last_det.get_center()

                # Calculate distance
                distance = np.sqrt(
                    (det_center[0] - last_center[0]) ** 2 +
                    (det_center[1] - last_center[1]) ** 2
                )

                if distance < best_distance and distance < 100:  # Max 100 pixels movement
                    best_distance = distance
                    best_tracker_id = tracker_id

            # Update existing tracker or create new one
            if best_tracker_id is not None:
                self.trackers[best_tracker_id].update(detection, self.frame_count)
                matched_trackers.add(best_tracker_id)
            else:
                # Create new tracker
                new_tracker = PersonTracker(self.next_person_id, detection)
                self.trackers[self.next_person_id] = new_tracker
                matched_trackers.add(self.next_person_id)
                self.next_person_id += 1

        # Check for falls in all active trackers
        for tracker_id, tracker in list(self.trackers.items()):
            # Remove old trackers
            if self.frame_count - tracker.last_seen_frame > 30:
                del self.trackers[tracker_id]
                continue

            # Check for fall conditions
            if self._is_fallen(tracker, frame_height):
                if not tracker.is_fallen:
                    # New fall detected
                    tracker.is_fallen = True
                    tracker.fall_start_frame = self.frame_count

                    fall_event = self._create_fall_event(tracker, frame_height)
                    fall_events.append(fall_event)
                    logger.warning(f"Fall detected for person {tracker_id}")

                elif tracker.is_fallen:
                    # Check if fall duration threshold is met
                    fall_duration_frames = self.frame_count - tracker.fall_start_frame
                    fall_duration_seconds = fall_duration_frames / self.fps

                    if fall_duration_seconds >= self.duration_seconds:
                        # Confirmed fall - person hasn't gotten up
                        pass  # Could emit ongoing fall event
            else:
                # Person recovered
                if tracker.is_fallen:
                    logger.info(f"Person {tracker_id} recovered from fall")
                tracker.is_fallen = False
                tracker.fall_start_frame = None

        return fall_events

    def _is_fallen(self, tracker: PersonTracker, frame_height: int) -> bool:
        """
        Determine if a person is fallen based on rules

        Args:
            tracker: Person tracker
            frame_height: Frame height in pixels

        Returns:
            True if person appears to be fallen
        """
        if len(tracker.detections_history) < 3:
            return False

        # Rule 1: Aspect ratio check (width > height suggests lying down)
        aspect_ratio = tracker.get_aspect_ratio()

        # Rule 2: Height relative to frame (very short person might be on ground)
        height_ratio = tracker.get_height_ratio(frame_height)

        # Rule 3: Vertical position (lower in frame)
        vertical_pos = tracker.get_vertical_position()

        # Combine rules
        is_horizontal = aspect_ratio > self.aspect_ratio_threshold
        is_short = height_ratio < self.height_threshold
        is_low_in_frame = vertical_pos > (frame_height * 0.5)

        # Fall if person is horizontal OR (short and low in frame)
        return is_horizontal or (is_short and is_low_in_frame)

    def _create_fall_event(self, tracker: PersonTracker, frame_height: int) -> Dict:
        """
        Create fall event data

        Args:
            tracker: Person tracker
            frame_height: Frame height

        Returns:
            Fall event dictionary
        """
        latest_det = tracker.detections_history[-1]

        return {
            "person_id": tracker.person_id,
            "confidence": latest_det.confidence,
            "box": latest_det.box,
            "aspect_ratio": tracker.get_aspect_ratio(),
            "height_ratio": tracker.get_height_ratio(frame_height),
            "frame_number": self.frame_count
        }


class SmokingDetector:
    """
    Simple smoking detection using hand-to-face proximity
    This is a simplified implementation - production would need a specialized model
    """

    def __init__(self, config: dict):
        """Initialize smoking detector"""
        self.hand_to_mouth_distance = config.get('hand_to_mouth_distance', 50)
        self.confidence_threshold = config.get('confidence_threshold', 0.6)

    def detect_smoking(
        self,
        person_detections: List[Detection],
        all_detections: List[Detection]
    ) -> List[Dict]:
        """
        Detect potential smoking behavior

        This is a placeholder implementation.
        Real implementation would need:
        - Hand keypoint detection
        - Object detection for cigarettes
        - Temporal analysis

        Args:
            person_detections: Person detections
            all_detections: All detections including objects

        Returns:
            List of smoking events
        """
        # Placeholder: In real implementation, check for:
        # 1. Person with hand near face
        # 2. Small object (cigarette) near hand
        # 3. Smoke/vapor detection

        # For now, return empty list
        # This should be replaced with actual smoking detection model
        return []


class FightDetector:
    """
    Simple fight detection using motion and proximity
    This is a simplified implementation
    """

    def __init__(self):
        """Initialize fight detector"""
        self.proximity_threshold = 100  # pixels

    def detect_fight(self, person_detections: List[Detection]) -> List[Dict]:
        """
        Detect potential fight/violence

        Placeholder implementation.
        Real implementation would need:
        - Pose estimation for aggressive poses
        - Motion analysis
        - Multi-person interaction analysis

        Args:
            person_detections: List of person detections

        Returns:
            List of fight events
        """
        fight_events = []

        # Check for multiple people in close proximity with high motion
        if len(person_detections) >= 2:
            # Calculate distances between people
            for i, det1 in enumerate(person_detections):
                for det2 in person_detections[i + 1:]:
                    center1 = det1.get_center()
                    center2 = det2.get_center()

                    distance = np.sqrt(
                        (center1[0] - center2[0]) ** 2 +
                        (center1[1] - center2[1]) ** 2
                    )

                    # Very close proximity (potential fight)
                    if distance < self.proximity_threshold:
                        # In real implementation, check for rapid motion
                        # For now, this is just a placeholder
                        pass

        return fight_events
