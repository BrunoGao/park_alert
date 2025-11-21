"""
Event Sender Module
Handles sending events to backend API
"""
import requests
import time
from typing import Dict, Any, Optional
from loguru import logger


class EventSender:
    """Sends events to backend API with retry logic"""

    def __init__(self, backend_config: dict):
        """
        Initialize event sender

        Args:
            backend_config: Backend configuration dict
        """
        self.backend_url = backend_config.get('url', 'http://localhost:8000')
        self.ingest_endpoint = backend_config.get('ingest_endpoint', '/api/events/ingest')
        self.timeout = backend_config.get('timeout', 10)
        self.retry_attempts = backend_config.get('retry_attempts', 3)
        self.retry_delay = backend_config.get('retry_delay', 2)

        self.full_url = f"{self.backend_url}{self.ingest_endpoint}"

        # Statistics
        self.sent_count = 0
        self.failed_count = 0

        logger.info(f"Event sender initialized: {self.full_url}")

    def send_event(self, event: Dict[str, Any]) -> bool:
        """
        Send event to backend API

        Args:
            event: Event dictionary

        Returns:
            True if successful, False otherwise
        """
        for attempt in range(1, self.retry_attempts + 1):
            try:
                logger.debug(f"Sending event {event['event_id']} (attempt {attempt}/{self.retry_attempts})")

                response = requests.post(
                    self.full_url,
                    json=event,
                    timeout=self.timeout,
                    headers={'Content-Type': 'application/json'}
                )

                response.raise_for_status()

                self.sent_count += 1
                logger.info(f"Event {event['event_id']} sent successfully ({event['event_type']})")
                return True

            except requests.exceptions.Timeout:
                logger.warning(f"Timeout sending event (attempt {attempt}/{self.retry_attempts})")
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                else:
                    self.failed_count += 1
                    logger.error(f"Failed to send event {event['event_id']} after {self.retry_attempts} attempts (timeout)")

            except requests.exceptions.ConnectionError as e:
                logger.warning(f"Connection error (attempt {attempt}/{self.retry_attempts}): {e}")
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                else:
                    self.failed_count += 1
                    logger.error(f"Failed to send event {event['event_id']} after {self.retry_attempts} attempts (connection error)")

            except requests.exceptions.HTTPError as e:
                status_code = e.response.status_code
                logger.error(f"HTTP error {status_code}: {e.response.text}")

                # Don't retry on client errors (4xx)
                if 400 <= status_code < 500:
                    self.failed_count += 1
                    logger.error(f"Client error for event {event['event_id']}, not retrying")
                    return False

                # Retry on server errors (5xx)
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                else:
                    self.failed_count += 1
                    logger.error(f"Failed to send event {event['event_id']} after {self.retry_attempts} attempts (HTTP error)")

            except Exception as e:
                logger.error(f"Unexpected error sending event: {e}")
                if attempt < self.retry_attempts:
                    time.sleep(self.retry_delay)
                else:
                    self.failed_count += 1
                    logger.error(f"Failed to send event {event['event_id']} after {self.retry_attempts} attempts (unexpected error)")

        return False

    def get_statistics(self) -> Dict[str, int]:
        """
        Get sending statistics

        Returns:
            Dict with sent_count and failed_count
        """
        return {
            "sent": self.sent_count,
            "failed": self.failed_count,
            "total": self.sent_count + self.failed_count
        }

    def test_connection(self) -> bool:
        """
        Test connection to backend API

        Returns:
            True if backend is reachable, False otherwise
        """
        try:
            health_url = f"{self.backend_url}/health"
            response = requests.get(health_url, timeout=5)
            response.raise_for_status()

            logger.info(f"Backend connection test successful: {health_url}")
            return True

        except Exception as e:
            logger.error(f"Backend connection test failed: {e}")
            return False
