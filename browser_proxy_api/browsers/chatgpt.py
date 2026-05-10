"""ChatGPT browser handler implementation."""

from typing import Optional, Dict, Any, List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging
import time
import base64
import config
from .base import BaseBrowserHandler
from utils.helpers import BrowserError

logger = logging.getLogger(__name__)


class ChatGPTHandler(BaseBrowserHandler):
    """Handler for ChatGPT browser automation."""
    
    # Updated selectors - these may need adjustment based on current ChatGPT HTML structure
    TEXTAREA_SELECTOR = "textarea"
    SEND_BUTTON_SELECTOR = "button[data-testid='send-button']"
    RESPONSE_CONTAINER_SELECTOR = "article[data-message-author-role='assistant']"
    MESSAGE_CONTENT_SELECTOR = ".markdown, .prose"
    IMAGE_GENERATION_SELECTOR = "img[data-message-author-role='assistant']"
    
    def __init__(self, headless: bool = None):
        super().__init__(headless)
        self.current_conversation_url: Optional[str] = None
    
    def get_name(self) -> str:
        return "ChatGPT"
    
    def get_base_url(self) -> str:
        return config.CHATGPT_URL
    
    def navigate_to_site(self) -> None:
        """Navigate to ChatGPT and wait for login/chat interface."""
        super().navigate_to_site()
        
        # Wait for chat interface to be ready
        try:
            if self.wait:
                # Wait for textarea or login page indicators
                self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, self.TEXTAREA_SELECTOR))
                )
                logger.info("ChatGPT interface loaded")
        except TimeoutException:
            logger.warning("ChatGPT interface may require manual login")
            # Continue anyway - user might already be logged in
    
    def send_message(self, message: str) -> str:
        """Send a text message to ChatGPT and get response."""
        if not self.driver or not self.wait:
            raise BrowserError("Browser not initialized")
        
        try:
            # Find the textarea and type the message
            textarea = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, self.TEXTAREA_SELECTOR))
            )
            
            # Clear and send message
            textarea.clear()
            textarea.send_keys(message)
            
            # Send by pressing Enter
            textarea.send_keys(Keys.ENTER)
            
            logger.info(f"Message sent to ChatGPT: {message[:50]}...")
            
            # Wait for response
            response_text = self._wait_for_response()
            
            # Check for generated images
            generated_images = self.check_for_generated_images()
            
            return response_text
            
        except Exception as e:
            logger.error(f"Failed to send message: {str(e)}")
            raise BrowserError(f"Failed to send message: {str(e)}")
    
    def send_image_and_message(self, image_base64: str, message: str = "") -> Dict[str, Any]:
        """
        Send an image with optional text message to ChatGPT.
        
        Note: ChatGPT's image upload via automation is complex and may require
        file upload handling. This is a simplified implementation.
        """
        if not self.driver or not self.wait:
            raise BrowserError("Browser not initialized")
        
        try:
            # For image upload, we need to handle file input
            # This is a simplified version - actual implementation may vary
            
            # First, send the text message if provided
            if message:
                response_text = self.send_message(message)
            else:
                response_text = "Image uploaded (manual interaction may be required)"
            
            # In a full implementation, you would:
            # 1. Click the attachment/upload button
            # 2. Handle the file input dialog
            # 3. Wait for image processing
            # 4. Then send the message
            
            return {
                "response_text": response_text,
                "generated_images": []
            }
            
        except Exception as e:
            logger.error(f"Failed to send image and message: {str(e)}")
            raise BrowserError(f"Failed to send image: {str(e)}")
    
    def _wait_for_response(self) -> str:
        """Wait for ChatGPT response and extract it."""
        if not self.wait:
            raise BrowserError("Wait object not initialized")
        
        try:
            # Wait for response container to appear
            self.wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, self.RESPONSE_CONTAINER_SELECTOR)
                )
            )
            
            # Give it a moment to fully render
            time.sleep(2)
            
            # Extract the response text
            return self.extract_response_text()
            
        except TimeoutException:
            logger.warning("Timeout waiting for ChatGPT response")
            return "Response timeout - please try again"
    
    def extract_response_text(self) -> str:
        """Extract the latest response text from ChatGPT."""
        if not self.driver:
            raise BrowserError("Browser not initialized")
        
        try:
            # Find all response containers and get the last one
            responses = self.driver.find_elements(
                By.CSS_SELECTOR, self.RESPONSE_CONTAINER_SELECTOR
            )
            
            if not responses:
                return ""
            
            # Get the last response
            last_response = responses[-1]
            
            # Try to find content within the response
            content_elements = last_response.find_elements(
                By.CSS_SELECTOR, self.MESSAGE_CONTENT_SELECTOR
            )
            
            if content_elements:
                return content_elements[-1].text
            
            # Fallback: get all text
            return last_response.text
            
        except Exception as e:
            logger.error(f"Failed to extract response: {str(e)}")
            return ""
    
    def check_for_generated_images(self) -> List[str]:
        """Check if ChatGPT generated any images (DALL-E)."""
        if not self.driver:
            return []
        
        try:
            images = []
            
            # Look for images in the latest response
            responses = self.driver.find_elements(
                By.CSS_SELECTOR, self.RESPONSE_CONTAINER_SELECTOR
            )
            
            if not responses:
                return []
            
            last_response = responses[-1]
            img_elements = last_response.find_elements(By.TAG_NAME, "img")
            
            for img in img_elements:
                try:
                    src = img.get_attribute("src")
                    if src and src.startswith("data:image"):
                        # Extract base64 data
                        images.append(src.split(",")[1])
                except Exception:
                    continue
            
            return images
            
        except Exception as e:
            logger.error(f"Failed to check for generated images: {str(e)}")
            return []
    
    def is_logged_in(self) -> bool:
        """Check if user is logged into ChatGPT."""
        if not self.driver:
            return False
        
        try:
            # Check for elements that indicate logged-in state
            textarea = self.driver.find_elements(By.CSS_SELECTOR, self.TEXTAREA_SELECTOR)
            return len(textarea) > 0
        except Exception:
            return False
