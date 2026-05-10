# Browser Proxy API - Comprehensive Documentation

## Overview

This project provides a Python-based API proxy that automates browser interactions with ChatGPT and Gemini web interfaces using Firefox in guest/private mode. It allows you to send text messages, images, and receive responses through a RESTful API.

## Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────┐
│   Client App    │────▶│  FastAPI     │────▶│  Browser        │
│                 │◀────│  Server      │◀────│  Automation     │
└─────────────────┘     └──────────────┘     └─────────────────┘
                              │                      │
                              │                      ▼
                              │            ┌─────────────────┐
                              │            │  ChatGPT/Gemini │
                              │            │  Web Interface  │
                              │            └─────────────────┘
                              ▼
                     ┌─────────────────┐
                     │  Response with  │
                     │  Text/Images    │
                     └─────────────────┘
```

## Project Structure

```
browser_proxy_api/
├── config.py              # Configuration settings
├── main.py               # Entry point
├── requirements.txt      # Python dependencies
├── api/
│   ├── __init__.py
│   ├── server.py         # FastAPI server setup
│   └── routes.py         # API endpoint definitions
├── browsers/
│   ├── __init__.py
│   ├── base.py           # Abstract base browser class
│   ├── chatgpt.py        # ChatGPT-specific handler
│   └── gemini.py         # Gemini-specific handler
├── utils/
│   ├── __init__.py
│   ├── image_processor.py # Image validation & processing
│   └── helpers.py        # Utility functions
└── models/
    ├── __init__.py
    └── schemas.py        # Pydantic data models
```

## Features

### Supported Operations
- ✅ Text-only conversations
- ✅ Image + text conversations  
- ✅ Detection of AI-generated images (DALL-E, Imagen)
- ✅ Firefox private/guest mode automation
- ✅ RESTful API with OpenAPI documentation
- ✅ Conversation ID tracking
- ✅ Base64 image encoding/decoding

### API Endpoints

#### Health Check
```bash
GET /api/v1/health
```

#### Text Chat
```bash
POST /api/v1/chat/chatgpt
POST /api/v1/chat/gemini

Body:
{
  "message": "Hello, how are you?",
  "conversation_id": "optional-id"
}
```

#### Image + Text Chat
```bash
POST /api/v1/image/chatgpt
POST /api/v1/image/gemini

Body:
{
  "message": "What's in this image?",
  "image_base64": "iVBORw0KGgoAAAANSUhEUg...",
  "image_format": "png",
  "conversation_id": "optional-id"
}
```

## Installation

### Prerequisites
1. **Python 3.8+** installed
2. **Firefox** browser installed
3. **geckodriver** (automatically downloaded by webdriver-manager)

### Step 1: Install Dependencies
```bash
cd browser_proxy_api
pip install -r requirements.txt
```

### Step 2: Verify Firefox Installation
```bash
firefox --version
```

### Step 3: Configure Settings (Optional)
Edit `config.py` or use environment variables:
```bash
export API_HOST=0.0.0.0
export API_PORT=8000
export BROWSER_HEADLESS=false
export LOG_LEVEL=INFO
```

### Step 4: Start the Server
```bash
python main.py
```

## Usage Examples

### Example 1: Simple Text Chat with ChatGPT

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/chat/chatgpt",
    json={
        "message": "Explain quantum computing in simple terms"
    }
)

result = response.json()
print(result["response_text"])
```

### Example 2: Send Image to Gemini

```python
import requests
import base64

# Read and encode image
with open("photo.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode('utf-8')

response = requests.post(
    "http://localhost:8000/api/v1/image/gemini",
    json={
        "message": "Describe this image",
        "image_base64": image_data,
        "image_format": "jpg"
    }
)

result = response.json()
print(result["response_text"])
```

### Example 3: Detect Generated Images

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/chat/chatgpt",
    json={
        "message": "Generate an image of a sunset over mountains"
    }
)

result = response.json()

if result.get("generated_images"):
    print(f"Generated {len(result['generated_images'])} images")
    for i, img_base64 in enumerate(result["generated_images"]):
        # Save the image
        with open(f"generated_{i}.png", "wb") as f:
            f.write(base64.b64decode(img_base64))
else:
    print("No images generated")
    print(result["response_text"])
```

## HTML Page Analysis Flow

The handlers analyze ChatGPT and Gemini pages using these strategies:

### ChatGPT Page Structure
```html
<article data-message-author-role="assistant">
  <div class="markdown prose">
    <!-- Response content here -->
  </div>
  <img src="data:image/png;base64,..." /> <!-- If DALL-E generated -->
</article>
```

### Gemini Page Structure
```html
<div class="response-container">
  <div class="markdown-content">
    <!-- Response content here -->
  </div>
  <img src="data:image/png;base64,..." /> <!-- If Imagen generated -->
</div>
```

### Selector Strategy
1. **Textarea**: Find input field for typing messages
2. **Send Button**: Locate send button (or use Enter key)
3. **Response Container**: Wait for assistant response elements
4. **Image Detection**: Scan for img tags with data URLs
5. **Text Extraction**: Parse markdown/prose content

## Image Generation Flow

```
User Request → API → Browser Handler → ChatGPT/Gemini
                                              ↓
                                    Wait for Response
                                              ↓
                                    Check for <img> tags
                                              ↓
                                    Extract base64 data
                                              ↓
                                    Return in response
```

## Best Practices Implemented

1. **Clean Code**: Modular architecture with separation of concerns
2. **Error Handling**: Comprehensive try-catch blocks with logging
3. **Type Safety**: Full type hints using Python typing
4. **Configuration**: Environment-based configuration
5. **Logging**: Structured logging at all levels
6. **Validation**: Input validation for images and text
7. **Resource Management**: Proper browser cleanup on shutdown
8. **Documentation**: Inline docstrings and API docs

## Troubleshooting

### Browser Won't Start
- Ensure Firefox is installed
- Check if geckodriver is accessible
- Try running without headless mode first

### Login Required
- The browser opens in private mode
- You may need to manually log in on first run
- Consider using a persistent profile for production

### Selectors Not Working
- ChatGPT and Gemini update their UI frequently
- Check browser console for current element selectors
- Update selectors in `chatgpt.py` and `gemini.py`

### Timeout Errors
- Increase `BROWSER_TIMEOUT` in config
- Check network connectivity
- Some responses take longer for complex queries

## Security Considerations

⚠️ **Important Notes:**

1. This tool automates browser interactions - use responsibly
2. Respect terms of service of ChatGPT and Gemini
3. Don't use for spam or automated abuse
4. API has no authentication - add auth for production
5. CORS is open - restrict origins in production
6. Session cookies are not persisted in private mode

## Production Deployment

For production use, consider:

1. **Authentication**: Add API key or JWT authentication
2. **Rate Limiting**: Implement request rate limits
3. **Browser Pool**: Use multiple browser instances
4. **Persistent Profiles**: Use Firefox profiles for logged-in state
5. **Monitoring**: Add health checks and metrics
6. **Containerization**: Dockerize the application
7. **HTTPS**: Use reverse proxy with SSL termination

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
1. Check the logs for error messages
2. Verify Firefox installation
3. Ensure you're logged into the services
4. Review selector compatibility
