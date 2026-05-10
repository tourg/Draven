"""Pydantic models for API request/response schemas."""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class MessageType(str, Enum):
    TEXT = "text"
    IMAGE_TEXT = "image_text"
    IMAGE_ONLY = "image_only"


class ChatRequest(BaseModel):
    """Request model for text-only chat."""
    message: str = Field(..., min_length=1, max_length=10000)
    conversation_id: Optional[str] = None


class ImageChatRequest(BaseModel):
    """Request model for image + text chat."""
    message: str = Field(default="", max_length=10000)
    image_base64: str = Field(..., description="Base64 encoded image")
    image_format: str = Field(default="png", description="Image format (png, jpg, etc)")
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat interactions."""
    response_text: str
    conversation_id: str
    message_type: MessageType
    generated_images: Optional[List[str]] = Field(
        default=None, 
        description="Base64 encoded images if any were generated"
    )
    metadata: dict = Field(default_factory=dict)


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    chatgpt_available: bool
    gemini_available: bool
