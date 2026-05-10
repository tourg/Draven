"""Base browser handler class for ChatGPT and Gemini."""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import logging
import config
from utils.helpers import BrowserError, generate_conversation_id

logger = logging.getLogger(__name__)


class BaseBrowserHandler(ABC):
    """Abstract base class for browser automation handlers."""
    
    def __init__(self, headless: bool = None):
        """
        Initialize the browser handler.
        
        Args:
            headless: Run browser in headless mode (default from config)
        """
        self.headless = headless if headless is not None else config.BROWSER_HEADLESS
        self.driver: Optional[webdriver.Firefox] = None
        self.wait: Optional[WebDriverWait] = None
        self.conversation_id = generate_conversation_id()
        self.is_initialized = False
        
    def start_browser(self) -> None:
        """Start Firefox browser in guest/private mode."""
        try:
            options = Options()
            
            if self.headless:
                options.add_argument("--headless")
            
            # Private browsing mode (guest mode)
            options.add_argument("-private")
            
            # Additional privacy and performance settings
            options.add_argument("--disable-gpu")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            
            # Set user agent to avoid detection
            options.set_preference("general.useragent.override", 
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0")
            
            # Disable automation flags
            options.set_preference('dom.webdriver.enabled', False)
            options.set_preference('useAutomationExtension', False)
            
            # Create service
            service = Service()
            
            # Initialize driver
            self.driver = webdriver.Firefox(options=options, service=service)
            self.driver.set_page_load_timeout(config.BROWSER_TIMEOUT)
            self.wait = WebDriverWait(self.driver, config.WAIT_FOR_RESPONSE)
            
            self.is_initialized = True
            logger.info(f"{self.get_name()} browser started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start browser: {str(e)}")
            raise BrowserError(f"Failed to initialize browser: {str(e)}")
    
    def stop_browser(self) -> None:
        """Stop the browser and clean up resources."""
        if self.driver:
            try:
                self.driver.quit()
                logger.info(f"{self.get_name()} browser stopped")
            except Exception as e:
                logger.warning(f"Error stopping browser: {str(e)}")
            finally:
                self.driver = None
                self.wait = None
                self.is_initialized = False
    
    def navigate_to_site(self) -> None:
        """Navigate to the chat site."""
        if not self.driver:
            raise BrowserError("Browser not initialized")
        
        try:
            url = self.get_base_url()
            self.driver.get(url)
            logger.info(f"Navigated to {url}")
            
            # Wait for page to load
            self.wait_for_page_load()
            
        except TimeoutException:
            logger.warning(f"Navigation timeout to {self.get_base_url()}")
            raise BrowserError("Navigation timeout")
        except Exception as e:
            logger.error(f"Navigation failed: {str(e)}")
            raise BrowserError(f"Navigation failed: {str(e)}")
    
    def wait_for_page_load(self) -> None:
        """Wait for the main page elements to load."""
        if not self.wait:
            raise BrowserError("Wait object not initialized")
        
        try:
            # Wait for any significant element on the page
            self.wait.until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
        except TimeoutException:
            raise BrowserError("Page load timeout")
    
    @abstractmethod
    def get_name(self) -> str:
        """Return the name of the service (ChatGPT or Gemini)."""
        pass
    
    @abstractmethod
    def get_base_url(self) -> str:
        """Return the base URL for the service."""
        pass
    
    @abstractmethod
    def send_message(self, message: str) -> str:
        """
        Send a text message and return the response.
        
        Args:
            message: The message to send
            
        Returns:
            The response text
        """
        pass
    
    @abstractmethod
    def send_image_and_message(self, image_base64: str, message: str = "") -> Dict[str, Any]:
        """
        Send an image with optional text message.
        
        Args:
            image_base64: Base64 encoded image
            message: Optional text message
            
        Returns:
            Dictionary with response text and any generated images
        """
        pass
    
    @abstractmethod
    def check_for_generated_images(self) -> List[str]:
        """
        Check if the response contains generated images.
        
        Returns:
            List of base64 encoded images
        """
        pass
    
    @abstractmethod
    def extract_response_text(self) -> str:
        """
        Extract the response text from the page.
        
        Returns:
            The response text
        """
        pass
    
    def ensure_browser_running(self) -> None:
        """Ensure browser is running, restart if needed."""
        if not self.is_initialized or not self.driver:
            logger.info("Browser not running, starting...")
            self.start_browser()
            self.navigate_to_site()
