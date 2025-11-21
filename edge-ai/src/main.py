"""
Edge AI Service Main Entry Point
"""
import sys
import time
import cv2
from pathlib import Path
from datetime import datetime
from loguru import logger

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_loader import ConfigLoader
from src.video_stream import VideoStreamReader
from src.detector import YOLODetector
from src.pose_estimator import FallDetector
from src.event_builder import EventBuilder
from src.event_sender import EventSender


def setup_logging(config: dict):
    """
    Setup logging configuration

    Args:
        config: Configuration dictionary
    """
    log_config = config.get('logging', {})
    log_level = log_config.get('level', 'INFO')
    log_file = log_config.get('file', 'logs/edge-ai.log')

    # Create logs directory if it doesn't exist
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure loguru
    logger.remove()  # Remove default handler
    logger.add(
        sys.stderr,
        level=log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
    )
    logger.add(
        log_file,
        level=log_level,
        rotation="10 MB",
        retention="7 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
    )

    logger.info(f"Logging initialized at level: {log_level}")


def save_snapshot(frame, snapshot_dir: Path, event_id: str) -> str:
    """
    Save frame snapshot to disk

    Args:
        frame: Frame to save
        snapshot_dir: Directory to save snapshots
        event_id: Event ID for filename

    Returns:
        Path to saved snapshot
    """
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{event_id}.jpg"
    filepath = snapshot_dir / filename
    cv2.imwrite(str(filepath), frame)
    return str(filepath)


def main():
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("Edge AI Service Starting")
    logger.info("=" * 60)

    try:
        # Load configuration
        config_loader = ConfigLoader("configs/edge_config.yaml")
        config = config_loader.load()

        # Setup logging
        setup_logging(config)

        # Get device information
        device_id = config_loader.get('device.id', 'unknown')
        device_name = config_loader.get('device.name', 'Unknown Device')
        area_name = config_loader.get('device.location.area_name', 'Unknown Area')

        logger.info(f"Device ID: {device_id}")
        logger.info(f"Device Name: {device_name}")
        logger.info(f"Area: {area_name}")

        # Initialize components
        logger.info("Initializing detection modules...")

        # Video stream
        video_config = config.get('video', {})
        video_reader = VideoStreamReader(video_config)

        # YOLO detector
        detection_config = config.get('detection', {})
        yolo_config = detection_config.get('yolo', {})
        detector = YOLODetector(yolo_config)

        # Fall detector
        fall_config = detection_config.get('fall_detection', {})
        fall_detector = FallDetector(fall_config)

        # Event builder
        device_config = config.get('device', {})
        event_builder = EventBuilder(device_config)

        # Event sender
        backend_config = config.get('backend', {})
        event_sender = EventSender(backend_config)

        # Test backend connection
        if not event_sender.test_connection():
            logger.warning("Backend not reachable. Events will fail to send.")

        # Snapshot directory
        snapshot_config = config.get('snapshot', {})
        snapshot_dir = Path(snapshot_config.get('local_path', 'snapshots'))

        # Feature flags
        enable_fall = detection_config.get('enable_fall', True)
        enable_trash = detection_config.get('enable_trash', True)

        logger.info("All modules initialized successfully")

        # Connect to video stream
        if not video_reader.connect():
            logger.error("Failed to connect to video source")
            return 1

        logger.info("Starting video processing loop...")

        # Main processing loop
        frame_count = 0
        start_time = time.time()
        last_event_times = {}  # Track last event time per type

        try:
            while True:
                result = video_reader.read_frame()

                if result is None:
                    logger.error("Video stream not available")
                    break

                ret, frame = result

                if not ret or frame is None:
                    logger.warning("Failed to read frame, attempting to reconnect...")
                    time.sleep(2)
                    if not video_reader.connect():
                        logger.error("Reconnection failed")
                        break
                    continue

                frame_count += 1
                frame_height = frame.shape[0]

                # Run YOLO detection
                detections = detector.detect(frame)

                # Process detections for different event types
                events_to_send = []

                # 1. Trash detection
                if enable_trash and detections:
                    trash_event = event_builder.build_trash_event(detections)
                    if trash_event:
                        if event_builder.should_trigger_event(
                            "TRASH",
                            trash_event['confidence'],
                            last_event_times.get('TRASH')
                        ):
                            # Save snapshot
                            snapshot_path = save_snapshot(frame, snapshot_dir, trash_event['event_id'])
                            trash_event['media']['snapshot_url'] = snapshot_path

                            events_to_send.append(trash_event)
                            last_event_times['TRASH'] = datetime.utcnow()

                # 2. Fall detection
                if enable_fall:
                    fall_events = fall_detector.update(detections, frame_height)
                    for fall_data in fall_events:
                        fall_event = event_builder.build_fall_event(fall_data)
                        if event_builder.should_trigger_event(
                            "FALL",
                            fall_event['confidence'],
                            last_event_times.get(f'FALL_{fall_data["person_id"]}'),
                            cooldown_seconds=5
                        ):
                            # Save snapshot
                            snapshot_path = save_snapshot(frame, snapshot_dir, fall_event['event_id'])
                            fall_event['media']['snapshot_url'] = snapshot_path

                            events_to_send.append(fall_event)
                            last_event_times[f'FALL_{fall_data["person_id"]}'] = datetime.utcnow()

                # Send events to backend
                for event in events_to_send:
                    event_sender.send_event(event)

                # Log progress
                if frame_count % 100 == 0:
                    elapsed = time.time() - start_time
                    fps = frame_count / elapsed
                    stats = event_sender.get_statistics()
                    logger.info(
                        f"Processed {frame_count} frames, FPS: {fps:.2f}, "
                        f"Events sent: {stats['sent']}, Failed: {stats['failed']}, "
                        f"Detections: {len(detections)}"
                    )

                # Debug info
                if frame_count % 30 == 0 and detections:
                    detected_labels = [d.label for d in detections]
                    logger.debug(f"Frame {frame_count}: Detected {detected_labels}")

        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")

        finally:
            video_reader.release()
            elapsed = time.time() - start_time
            stats = event_sender.get_statistics()

            logger.info("=" * 60)
            logger.info("Edge AI Service Statistics")
            logger.info("=" * 60)
            logger.info(f"Total frames processed: {frame_count}")
            logger.info(f"Total time: {elapsed:.2f} seconds")
            logger.info(f"Average FPS: {frame_count / elapsed:.2f}")
            logger.info(f"Events sent: {stats['sent']}")
            logger.info(f"Events failed: {stats['failed']}")
            logger.info("=" * 60)

        logger.info("Edge AI Service stopped successfully")
        return 0

    except Exception as e:
        logger.exception(f"Fatal error in main: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
