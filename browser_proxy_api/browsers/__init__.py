"""Browsers package initialization."""

from .base import BaseBrowserHandler
from .chatgpt import ChatGPTHandler
from .gemini import GeminiHandler

__all__ = [
    "BaseBrowserHandler",
    "ChatGPTHandler",
    "GeminiHandler",
]
