#!/usr/bin/env python3
"""
Example client script for Browser Proxy API

This demonstrates how to use the API endpoints.
Make sure the server is running first: python main.py
"""

import requests
import base64
import json

BASE_URL = "http://localhost:8000/api/v1"


def health_check():
    """Check if the API is healthy."""
    print("\n=== Health Check ===")
    response = requests.get(f"{BASE_URL}/health")
    print(json.dumps(response.json(), indent=2))
    return response.json()


def chat_with_chatgpt(message: str):
    """Send a text message to ChatGPT."""
    print(f"\n=== Chat with ChatGPT ===")
    print(f"Message: {message}")
    
    response = requests.post(
        f"{BASE_URL}/chat/chatgpt",
        json={"message": message}
    )
    
    result = response.json()
    print(f"Response: {result['response_text'][:200]}...")
    
    if result.get('generated_images'):
        print(f"Generated {len(result['generated_images'])} images!")
    
    return result


def chat_with_gemini(message: str):
    """Send a text message to Gemini."""
    print(f"\n=== Chat with Gemini ===")
    print(f"Message: {message}")
    
    response = requests.post(
        f"{BASE_URL}/chat/gemini",
        json={"message": message}
    )
    
    result = response.json()
    print(f"Response: {result['response_text'][:200]}...")
    
    if result.get('generated_images'):
        print(f"Generated {len(result['generated_images'])} images!")
    
    return result


def send_image_to_chatgpt(image_path: str, message: str = "What's in this image?"):
    """Send an image to ChatGPT for analysis."""
    print(f"\n=== Send Image to ChatGPT ===")
    print(f"Image: {image_path}")
    print(f"Message: {message}")
    
    # Read and encode image
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode('utf-8')
    
    # Determine format
    image_format = image_path.split('.')[-1].lower()
    if image_format == 'jpg':
        image_format = 'jpeg'
    
    response = requests.post(
        f"{BASE_URL}/image/chatgpt",
        json={
            "message": message,
            "image_base64": image_data,
            "image_format": image_format
        }
    )
    
    result = response.json()
    print(f"Response: {result['response_text'][:200]}...")
    
    return result


def test_image_generation():
    """Test AI image generation capabilities."""
    print(f"\n=== Test Image Generation ===")
    
    # Request image generation from ChatGPT (DALL-E)
    response = requests.post(
        f"{BASE_URL}/chat/chatgpt",
        json={"message": "Generate an image of a cat wearing a hat"}
    )
    
    result = response.json()
    print(f"Response: {result['response_text'][:200]}...")
    
    if result.get('generated_images'):
        print(f"✓ Generated {len(result['generated_images'])} images")
        
        # Save the generated images
        for i, img_base64 in enumerate(result['generated_images']):
            filename = f"generated_image_{i}.png"
            with open(filename, "wb") as f:
                f.write(base64.b64decode(img_base64))
            print(f"  Saved: {filename}")
    else:
        print("No images generated (may require DALL-E access)")
    
    return result


def main():
    """Run example tests."""
    print("=" * 60)
    print("Browser Proxy API - Example Client")
    print("=" * 60)
    
    try:
        # Check health
        health = health_check()
        
        if not (health.get('chatgpt_available') or health.get('gemini_available')):
            print("\n⚠️  Warning: No services available.")
            print("Make sure you're logged into ChatGPT/Gemini in the browser.")
        
        # Example 1: Simple text chat
        chat_with_chatgpt("Hello! What can you do?")
        
        # Example 2: Chat with Gemini
        chat_with_gemini("Explain quantum computing in one sentence")
        
        # Example 3: Image generation test
        test_image_generation()
        
        # Example 4: Image analysis (if you have an image)
        # Uncomment and provide a valid image path:
        # send_image_to_chatgpt("test_image.jpg", "Describe this image")
        
        print("\n" + "=" * 60)
        print("Examples completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to API server")
        print("Make sure the server is running: python main.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
