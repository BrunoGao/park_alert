"""
Edge AI Service Main Entry Point
"""
import sys
import time
from pathlib import Path
from loguru import logger

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_loader import ConfigLoader
from src.video_stream import VideoStreamReader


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

        # Initialize video stream
        video_config = config.get('video', {})
        video_reader = VideoStreamReader(video_config)

        if not video_reader.connect():
            logger.error("Failed to connect to video source")
            return 1

        logger.info("Starting video processing loop...")

        # Main processing loop
        frame_count = 0
        start_time = time.time()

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

                # TODO: Call detector here (will be implemented in Task-2)
                # detections = detector.detect(frame)

                # Log progress every 100 frames
                if frame_count % 100 == 0:
                    elapsed = time.time() - start_time
                    fps = frame_count / elapsed
                    logger.info(f"Processed {frame_count} frames, FPS: {fps:.2f}")

                # For now, just show basic info
                if frame_count % 30 == 0:
                    logger.debug(f"Frame {frame_count}: shape={frame.shape}")

                # Small delay to control processing rate
                time.sleep(0.01)

        except KeyboardInterrupt:
            logger.info("Received interrupt signal, shutting down...")

        finally:
            video_reader.release()
            elapsed = time.time() - start_time
            logger.info(f"Processed {frame_count} frames in {elapsed:.2f} seconds")

        logger.info("Edge AI Service stopped successfully")
        return 0

    except Exception as e:
        logger.exception(f"Fatal error in main: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
