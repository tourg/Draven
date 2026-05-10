"""FastAPI server creation and configuration."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import config
from utils.helpers import setup_logging

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    
    # Setup logging
    setup_logging(config.LOG_LEVEL)
    
    # Create FastAPI app
    app = FastAPI(
        title="Browser Proxy API",
        description="API proxy for ChatGPT and Gemini using browser automation",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify allowed origins
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Import routes
    from api.routes import router
    
    # Include router
    app.include_router(router, prefix="/api/v1")
    
    @app.on_event("startup")
    async def startup_event():
        """Initialize resources on startup."""
        logger.info("Browser Proxy API starting up...")
        logger.info(f"Server will run on {config.HOST}:{config.PORT}")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        """Cleanup resources on shutdown."""
        logger.info("Browser Proxy API shutting down...")
        
        # Cleanup browser handlers
        try:
            from api.routes import chatgpt_handler, gemini_handler
            
            if chatgpt_handler:
                chatgpt_handler.stop_browser()
            
            if gemini_handler:
                gemini_handler.stop_browser()
                
        except Exception as e:
            logger.error(f"Error during shutdown cleanup: {str(e)}")
    
    @app.get("/")
    async def root():
        """Root endpoint with API information."""
        return {
            "name": "Browser Proxy API",
            "version": "1.0.0",
            "description": "API proxy for ChatGPT and Gemini",
            "docs": "/docs",
            "health": "/api/v1/health"
        }
    
    return app
