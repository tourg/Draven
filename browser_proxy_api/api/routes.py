"""API routes for ChatGPT and Gemini endpoints."""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict
import logging

from models.schemas import (
    ChatRequest,
    ImageChatRequest,
    ChatResponse,
    HealthResponse,
    MessageType,
)
from browsers import ChatGPTHandler, GeminiHandler
from utils.helpers import sanitize_text, generate_conversation_id
from utils.image_processor import validate_image

logger = logging.getLogger(__name__)

router = APIRouter()

# Global handler instances (in production, use dependency injection or a pool)
chatgpt_handler: ChatGPTHandler = None
gemini_handler: GeminiHandler = None


def get_chatgpt_handler() -> ChatGPTHandler:
    """Get or create ChatGPT handler instance."""
    global chatgpt_handler
    if chatgpt_handler is None:
        chatgpt_handler = ChatGPTHandler()
        chatgpt_handler.start_browser()
        chatgpt_handler.navigate_to_site()
    return chatgpt_handler


def get_gemini_handler() -> GeminiHandler:
    """Get or create Gemini handler instance."""
    global gemini_handler
    if gemini_handler is None:
        gemini_handler = GeminiHandler()
        gemini_handler.start_browser()
        gemini_handler.navigate_to_site()
    return gemini_handler


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check API and browser service health."""
    chatgpt_available = False
    gemini_available = False
    
    try:
        if chatgpt_handler and chatgpt_handler.is_initialized:
            chatgpt_available = chatgpt_handler.is_logged_in()
    except Exception:
        pass
    
    try:
        if gemini_handler and gemini_handler.is_initialized:
            gemini_available = gemini_handler.is_logged_in()
    except Exception:
        pass
    
    return HealthResponse(
        status="healthy",
        chatgpt_available=chatgpt_available,
        gemini_available=gemini_available
    )


@router.post("/chat/chatgpt", response_model=ChatResponse)
async def chat_with_chatgpt(request: ChatRequest):
    """
    Send a text message to ChatGPT and get response.
    
    - **message**: The text message to send
    - **conversation_id**: Optional conversation ID for context
    """
    try:
        handler = get_chatgpt_handler()
        
        # Sanitize input
        message = sanitize_text(request.message)
        
        if not message:
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Send message and get response
        response_text = handler.send_message(message)
        
        # Check for generated images
        generated_images = handler.check_for_generated_images()
        
        # Determine message type
        message_type = MessageType.IMAGE_TEXT if generated_images else MessageType.TEXT
        
        return ChatResponse(
            response_text=response_text,
            conversation_id=request.conversation_id or generate_conversation_id(),
            message_type=message_type,
            generated_images=generated_images if generated_images else None,
            metadata={"model": "chatgpt", "handler": "browser"}
        )
        
    except Exception as e:
        logger.error(f"ChatGPT error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"ChatGPT error: {str(e)}")


@router.post("/chat/gemini", response_model=ChatResponse)
async def chat_with_gemini(request: ChatRequest):
    """
    Send a text message to Gemini and get response.
    
    - **message**: The text message to send
    - **conversation_id**: Optional conversation ID for context
    """
    try:
        handler = get_gemini_handler()
        
        # Sanitize input
        message = sanitize_text(request.message)
        
        if not message:
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        # Send message and get response
        response_text = handler.send_message(message)
        
        # Check for generated images
        generated_images = handler.check_for_generated_images()
        
        # Determine message type
        message_type = MessageType.IMAGE_TEXT if generated_images else MessageType.TEXT
        
        return ChatResponse(
            response_text=response_text,
            conversation_id=request.conversation_id or generate_conversation_id(),
            message_type=message_type,
            generated_images=generated_images if generated_images else None,
            metadata={"model": "gemini", "handler": "browser"}
        )
        
    except Exception as e:
        logger.error(f"Gemini error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Gemini error: {str(e)}")


@router.post("/image/chatgpt", response_model=ChatResponse)
async def image_chat_with_chatgpt(request: ImageChatRequest):
    """
    Send an image with optional text to ChatGPT.
    
    - **image_base64**: Base64 encoded image
    - **image_format**: Image format (png, jpg, etc)
    - **message**: Optional text message
    - **conversation_id**: Optional conversation ID
    """
    try:
        handler = get_chatgpt_handler()
        
        # Validate image
        if not validate_image(request.image_base64, request.image_format):
            raise HTTPException(status_code=400, detail="Invalid image format or size")
        
        # Sanitize message
        message = sanitize_text(request.message) if request.message else ""
        
        # Send image and message
        result = handler.send_image_and_message(
            image_base64=request.image_base64,
            message=message
        )
        
        return ChatResponse(
            response_text=result["response_text"],
            conversation_id=request.conversation_id or generate_conversation_id(),
            message_type=MessageType.IMAGE_TEXT,
            generated_images=result.get("generated_images"),
            metadata={"model": "chatgpt", "handler": "browser", "has_image": True}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ChatGPT image error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"ChatGPT image error: {str(e)}")


@router.post("/image/gemini", response_model=ChatResponse)
async def image_chat_with_gemini(request: ImageChatRequest):
    """
    Send an image with optional text to Gemini.
    
    - **image_base64**: Base64 encoded image
    - **image_format**: Image format (png, jpg, etc)
    - **message**: Optional text message
    - **conversation_id**: Optional conversation ID
    """
    try:
        handler = get_gemini_handler()
        
        # Validate image
        if not validate_image(request.image_base64, request.image_format):
            raise HTTPException(status_code=400, detail="Invalid image format or size")
        
        # Sanitize message
        message = sanitize_text(request.message) if request.message else ""
        
        # Send image and message
        result = handler.send_image_and_message(
            image_base64=request.image_base64,
            message=message
        )
        
        return ChatResponse(
            response_text=result["response_text"],
            conversation_id=request.conversation_id or generate_conversation_id(),
            message_type=MessageType.IMAGE_TEXT,
            generated_images=result.get("generated_images"),
            metadata={"model": "gemini", "handler": "browser", "has_image": True}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gemini image error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Gemini image error: {str(e)}")
