"""
YOLO Detector Module
Handles object detection using YOLOv8
"""
import cv2
import numpy as np
from typing import List, Dict, Any, Optional
from pathlib import Path
from loguru import logger

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    logger.warning("Ultralytics YOLO not available. Install with: pip install ultralytics")


class Detection:
    """Detection result for a single object"""

    def __init__(self, label: str, confidence: float, box: tuple, class_id: int):
        """
        Initialize detection result

        Args:
            label: Class label name
            confidence: Detection confidence score (0-1)
            box: Bounding box (x1, y1, x2, y2)
            class_id: Class ID
        """
        self.label = label
        self.confidence = confidence
        self.box = box  # (x1, y1, x2, y2)
        self.class_id = class_id

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "label": self.label,
            "confidence": float(self.confidence),
            "box": {
                "x1": int(self.box[0]),
                "y1": int(self.box[1]),
                "x2": int(self.box[2]),
                "y2": int(self.box[3])
            },
            "class_id": int(self.class_id)
        }

    def get_center(self) -> tuple:
        """Get center point of bounding box"""
        x1, y1, x2, y2 = self.box
        return ((x1 + x2) / 2, (y1 + y2) / 2)

    def get_area(self) -> float:
        """Get area of bounding box"""
        x1, y1, x2, y2 = self.box
        return (x2 - x1) * (y2 - y1)


class YOLODetector:
    """YOLO-based object detector"""

    # Default COCO class names
    COCO_CLASSES = {
        0: 'person', 1: 'bicycle', 2: 'car', 3: 'motorcycle', 4: 'airplane',
        5: 'bus', 6: 'train', 7: 'truck', 8: 'boat', 9: 'traffic light',
        10: 'fire hydrant', 11: 'stop sign', 12: 'parking meter', 13: 'bench',
        14: 'bird', 15: 'cat', 16: 'dog', 17: 'horse', 18: 'sheep', 19: 'cow',
        20: 'elephant', 21: 'bear', 22: 'zebra', 23: 'giraffe', 24: 'backpack',
        25: 'umbrella', 26: 'handbag', 27: 'tie', 28: 'suitcase', 29: 'frisbee',
        30: 'skis', 31: 'snowboard', 32: 'sports ball', 33: 'kite', 34: 'baseball bat',
        35: 'baseball glove', 36: 'skateboard', 37: 'surfboard', 38: 'tennis racket',
        39: 'bottle', 40: 'wine glass', 41: 'cup', 42: 'fork', 43: 'knife',
        44: 'spoon', 45: 'bowl', 46: 'banana', 47: 'apple', 48: 'sandwich',
        49: 'orange', 50: 'broccoli', 51: 'carrot', 52: 'hot dog', 53: 'pizza',
        54: 'donut', 55: 'cake', 56: 'chair', 57: 'couch', 58: 'potted plant',
        59: 'bed', 60: 'dining table', 61: 'toilet', 62: 'tv', 63: 'laptop',
        64: 'mouse', 65: 'remote', 66: 'keyboard', 67: 'cell phone', 68: 'microwave',
        69: 'oven', 70: 'toaster', 71: 'sink', 72: 'refrigerator', 73: 'book',
        74: 'clock', 75: 'vase', 76: 'scissors', 77: 'teddy bear', 78: 'hair drier',
        79: 'toothbrush'
    }

    def __init__(self, config: dict):
        """
        Initialize YOLO detector

        Args:
            config: Detection configuration dict
        """
        self.config = config
        self.model_path = config.get('model_path', 'models/yolov8n.pt')
        self.confidence_threshold = config.get('confidence_threshold', 0.5)
        self.iou_threshold = config.get('iou_threshold', 0.45)
        self.device = config.get('device', 'cpu')

        self.model = None
        self.class_names = None

        if not YOLO_AVAILABLE:
            logger.error("YOLO not available. Cannot initialize detector.")
            return

        self._load_model()

    def _load_model(self):
        """Load YOLO model"""
        try:
            model_path = Path(self.model_path)

            # Auto-download if model doesn't exist
            if not model_path.exists():
                logger.info(f"Model not found at {model_path}. Will auto-download on first use.")

            logger.info(f"Loading YOLO model from {self.model_path}")
            self.model = YOLO(self.model_path)

            # Get class names from model
            self.class_names = self.model.names

            logger.info(f"YOLO model loaded successfully on {self.device}")
            logger.info(f"Model has {len(self.class_names)} classes")

        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise

    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Run detection on a frame

        Args:
            frame: Input image (numpy array)

        Returns:
            List of Detection objects
        """
        if self.model is None:
            logger.warning("Model not loaded. Returning empty detections.")
            return []

        try:
            # Run inference
            results = self.model(
                frame,
                conf=self.confidence_threshold,
                iou=self.iou_threshold,
                device=self.device,
                verbose=False
            )

            detections = []

            # Process results
            if len(results) > 0:
                result = results[0]

                # Extract boxes, classes, and confidences
                if result.boxes is not None and len(result.boxes) > 0:
                    boxes = result.boxes.xyxy.cpu().numpy()  # x1, y1, x2, y2
                    confidences = result.boxes.conf.cpu().numpy()
                    class_ids = result.boxes.cls.cpu().numpy().astype(int)

                    for box, conf, cls_id in zip(boxes, confidences, class_ids):
                        label = self.class_names.get(cls_id, f"class_{cls_id}")

                        detection = Detection(
                            label=label,
                            confidence=float(conf),
                            box=tuple(box),
                            class_id=int(cls_id)
                        )
                        detections.append(detection)

            return detections

        except Exception as e:
            logger.error(f"Detection failed: {e}")
            return []

    def filter_detections(
        self,
        detections: List[Detection],
        target_classes: Optional[List[str]] = None,
        min_confidence: Optional[float] = None
    ) -> List[Detection]:
        """
        Filter detections by class and confidence

        Args:
            detections: List of detections
            target_classes: List of class names to keep (None = keep all)
            min_confidence: Minimum confidence threshold (None = use default)

        Returns:
            Filtered list of detections
        """
        filtered = detections

        # Filter by class
        if target_classes:
            filtered = [d for d in filtered if d.label in target_classes]

        # Filter by confidence
        if min_confidence is not None:
            filtered = [d for d in filtered if d.confidence >= min_confidence]

        return filtered

    def draw_detections(
        self,
        frame: np.ndarray,
        detections: List[Detection],
        color: tuple = (0, 255, 0),
        thickness: int = 2
    ) -> np.ndarray:
        """
        Draw detections on frame

        Args:
            frame: Input image
            detections: List of detections to draw
            color: Box color (B, G, R)
            thickness: Line thickness

        Returns:
            Frame with drawn detections
        """
        result_frame = frame.copy()

        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det.box]

            # Draw box
            cv2.rectangle(result_frame, (x1, y1), (x2, y2), color, thickness)

            # Draw label
            label = f"{det.label} {det.confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

            # Background for text
            cv2.rectangle(
                result_frame,
                (x1, y1 - label_size[1] - 4),
                (x1 + label_size[0], y1),
                color,
                -1
            )

            # Text
            cv2.putText(
                result_frame,
                label,
                (x1, y1 - 2),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

        return result_frame
