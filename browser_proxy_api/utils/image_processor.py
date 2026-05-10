"""Utility functions for image processing."""

import base64
from io import BytesIO
from PIL import Image
from typing import Tuple, Optional
import config


def validate_image(image_base64: str, image_format: str) -> bool:
    """Validate image format and size."""
    try:
        # Decode base64
        image_data = base64.b64decode(image_base64)
        
        # Check size
        size_mb = len(image_data) / (1024 * 1024)
        if size_mb > config.MAX_IMAGE_SIZE_MB:
            return False
        
        # Check format
        if image_format.lower() not in config.SUPPORTED_IMAGE_FORMATS:
            return False
        
        # Validate it's a real image
        img = Image.open(BytesIO(image_data))
        img.verify()
        
        return True
    except Exception:
        return False


def resize_image_if_needed(
    image_base64: str, 
    image_format: str,
    max_width: int = 2048,
    max_height: int = 2048
) -> Tuple[str, bool]:
    """
    Resize image if it exceeds maximum dimensions.
    Returns (resized_base64, was_resized).
    """
    try:
        image_data = base64.b64decode(image_base64)
        img = Image.open(BytesIO(image_data))
        
        original_width, original_height = img.size
        
        if original_width <= max_width and original_height <= max_height:
            return image_base64, False
        
        # Calculate new dimensions maintaining aspect ratio
        ratio = min(max_width / original_width, max_height / original_height)
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)
        
        # Resize
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Convert back to base64
        buffer = BytesIO()
        img.save(buffer, format=image_format.upper() if image_format.upper() != "JPG" else "JPEG")
        resized_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return resized_base64, True
    except Exception as e:
        raise ValueError(f"Failed to resize image: {str(e)}")


def extract_images_from_response(html_content: str) -> list:
    """
    Extract generated images from HTML response.
    Looks for img tags with data URLs or specific classes.
    """
    images = []
    
    # Simple extraction - in production, use proper HTML parser
    import re
    
    # Find data URLs
    data_url_pattern = r'data:image/(png|jpg|jpeg|gif|webp);base64,([A-Za-z0-9+/=]+)'
    matches = re.findall(data_url_pattern, html_content)
    
    for fmt, data in matches:
        images.append({
            'format': fmt,
            'data': data
        })
    
    return images


def decode_base64_to_bytes(image_base64: str) -> bytes:
    """Decode base64 string to bytes."""
    return base64.b64decode(image_base64)


def encode_bytes_to_base64(image_bytes: bytes) -> str:
    """Encode bytes to base64 string."""
    return base64.b64encode(image_bytes).decode('utf-8')
