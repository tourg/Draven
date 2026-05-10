"""Configuration settings for Browser Proxy API."""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Server settings
HOST = os.getenv("API_HOST", "0.0.0.0")
PORT = int(os.getenv("API_PORT", 8000))

# Browser settings
BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
BROWSER_TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", 60))
WAIT_FOR_RESPONSE = int(os.getenv("WAIT_FOR_RESPONSE", 120))

# ChatGPT settings
CHATGPT_URL = "https://chat.openai.com"
CHATGPT_MODEL = os.getenv("CHATGPT_MODEL", "gpt-4o")

# Gemini settings
GEMINI_URL = "https://gemini.google.com"
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-pro")

# Image settings
MAX_IMAGE_SIZE_MB = 10
SUPPORTED_IMAGE_FORMATS = ["jpg", "jpeg", "png", "gif", "webp"]

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
