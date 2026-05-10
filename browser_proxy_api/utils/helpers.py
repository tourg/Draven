"""General utility helper functions."""

import logging
import uuid
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


def generate_conversation_id() -> str:
    """Generate a unique conversation ID."""
    return str(uuid.uuid4())


def setup_logging(level: str = "INFO") -> None:
    """Configure logging for the application."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def sanitize_text(text: str) -> str:
    """Sanitize text input by removing potentially harmful content."""
    if not text:
        return ""
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def get_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now().isoformat()


class TimeoutError(Exception):
    """Custom timeout exception."""
    pass


class BrowserError(Exception):
    """Custom browser operation exception."""
    pass


class ImageProcessingError(Exception):
    """Custom image processing exception."""
    pass
