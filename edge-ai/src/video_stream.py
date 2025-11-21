"""
Video stream reader module
Handles video input from RTSP, file, or camera
"""
import cv2
import time
from typing import Optional, Tuple
from loguru import logger


class VideoStreamReader:
    """Video stream reader for RTSP, file, or camera sources"""

    def __init__(self, config: dict):
        """
        Initialize video stream reader

        Args:
            config: Video configuration dict from YAML
        """
        self.config = config
        self.source_type = config.get('source_type', 'rtsp')
        self.cap: Optional[cv2.VideoCapture] = None
        self.frame_count = 0
        self.frame_skip = config.get('frame_skip', 1)
        self.resize_width = config.get('resize_width', 640)
        self.resize_height = config.get('resize_height', 480)

    def connect(self) -> bool:
        """
        Connect to video source

        Returns:
            True if connection successful, False otherwise
        """
        try:
            if self.source_type == 'rtsp':
                source = self.config.get('rtsp_url')
                logger.info(f"Connecting to RTSP stream: {source}")
            elif self.source_type == 'file':
                source = self.config.get('file_path')
                logger.info(f"Opening video file: {source}")
            elif self.source_type == 'camera':
                source = self.config.get('camera_index', 0)
                logger.info(f"Opening camera: {source}")
            else:
                logger.error(f"Unknown source type: {self.source_type}")
                return False

            self.cap = cv2.VideoCapture(source)

            if not self.cap.isOpened():
                logger.error(f"Failed to open video source: {source}")
                return False

            # Read one frame to verify
            ret, frame = self.cap.read()
            if not ret:
                logger.error("Failed to read frame from video source")
                return False

            logger.info(f"Successfully connected to video source")
            logger.info(f"Original resolution: {frame.shape[1]}x{frame.shape[0]}")

            return True

        except Exception as e:
            logger.error(f"Error connecting to video source: {e}")
            return False

    def read_frame(self) -> Optional[Tuple[bool, any]]:
        """
        Read next frame from video stream

        Returns:
            Tuple of (success, frame) or None if connection is not established
        """
        if self.cap is None or not self.cap.isOpened():
            logger.warning("Video capture not initialized or closed")
            return None

        # Frame skipping logic
        for _ in range(self.frame_skip):
            ret, frame = self.cap.read()
            if not ret:
                return False, None

        ret, frame = self.cap.read()

        if not ret:
            logger.warning("Failed to read frame")
            return False, None

        self.frame_count += 1

        # Resize frame if needed
        if self.resize_width and self.resize_height:
            frame = cv2.resize(frame, (self.resize_width, self.resize_height))

        return True, frame

    def release(self):
        """Release video capture resources"""
        if self.cap is not None:
            self.cap.release()
            logger.info("Video stream released")

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()
