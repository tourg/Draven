#!/usr/bin/env python3
"""
Browser Proxy API - Main Entry Point

This script starts the FastAPI server that provides API endpoints
for interacting with ChatGPT and Gemini through browser automation.

Usage:
    python main.py
    
Environment Variables:
    API_HOST: Host to bind to (default: 0.0.0.0)
    API_PORT: Port to listen on (default: 8000)
    BROWSER_HEADLESS: Run browsers in headless mode (default: false)
    LOG_LEVEL: Logging level (default: INFO)
"""

import uvicorn
import config
from api.server import create_app


def main():
    """Main entry point for the application."""
    
    # Create the FastAPI app
    app = create_app()
    
    # Log startup information
    print("=" * 60)
    print("Browser Proxy API")
    print("=" * 60)
    print(f"Server: {config.HOST}:{config.PORT}")
    print(f"Headless Mode: {config.BROWSER_HEADLESS}")
    print(f"Documentation: http://{config.HOST}:{config.PORT}/docs")
    print("=" * 60)
    print("\nImportant Notes:")
    print("- Firefox must be installed on your system")
    print("- You must be logged into ChatGPT and Gemini in the browser")
    print("- First request will start the browser automation")
    print("- Use Ctrl+C to stop the server\n")
    
    # Start the server
    uvicorn.run(
        app,
        host=config.HOST,
        port=config.PORT,
        log_level=config.LOG_LEVEL.lower(),
    )


if __name__ == "__main__":
    main()
