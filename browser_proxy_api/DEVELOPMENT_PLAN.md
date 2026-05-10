# Development Plan for Browser Proxy API

## Phase 1: Project Setup ✅ COMPLETED

### Structure Created
- [x] Main entry point (main.py)
- [x] Configuration module (config.py)
- [x] Requirements file (requirements.txt)
- [x] Package directories (api/, browsers/, utils/, models/)

### Core Components
- [x] FastAPI server setup
- [x] Pydantic models for request/response
- [x] Base browser handler class
- [x] ChatGPT-specific handler
- [x] Gemini-specific handler
- [x] Image processing utilities
- [x] Helper functions

## Phase 2: Implementation Details

### Browser Automation Strategy

#### Firefox Guest Mode
```python
# Private browsing mode
options.add_argument("-private")
# Anti-detection settings
options.set_preference('dom.webdriver.enabled', False)
options.set_preference('useAutomationExtension', False)
```

#### Page Analysis Flow

**ChatGPT:**
1. Navigate to https://chat.openai.com
2. Wait for textarea element
3. Type message and press Enter
4. Wait for response article elements
5. Extract text from markdown/prose divs
6. Check for img tags with data URLs (DALL-E)

**Gemini:**
1. Navigate to https://gemini.google.com
2. Wait for textarea[aria-label='Message Gemini']
3. Type message and press Enter
4. Wait for response-container elements
5. Extract text from markdown-content divs
6. Check for img tags with data URLs (Imagen)

### Image Handling Flow

```
Request with base64 image
        ↓
Validate image (size, format)
        ↓
Resize if needed (max 2048x2048)
        ↓
Send via browser automation
        ↓
Wait for response
        ↓
Check for generated images
        ↓
Extract base64 from img src
        ↓
Return in API response
```

### Selector Maintenance

Selectors are defined as class constants for easy updates:
```python
class ChatGPTHandler(BaseBrowserHandler):
    TEXTAREA_SELECTOR = "textarea"
    RESPONSE_CONTAINER_SELECTOR = "article[data-message-author-role='assistant']"
    MESSAGE_CONTENT_SELECTOR = ".markdown, .prose"
```

## Phase 3: API Endpoints

### Implemented Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/v1/health | Health check |
| POST | /api/v1/chat/chatgpt | Text chat with ChatGPT |
| POST | /api/v1/chat/gemini | Text chat with Gemini |
| POST | /api/v1/image/chatgpt | Image + text to ChatGPT |
| POST | /api/v1/image/gemini | Image + text to Gemini |

### Request/Response Models

**ChatRequest:**
```json
{
  "message": "string (required)",
  "conversation_id": "string (optional)"
}
```

**ImageChatRequest:**
```json
{
  "message": "string",
  "image_base64": "string (required)",
  "image_format": "string",
  "conversation_id": "string (optional)"
}
```

**ChatResponse:**
```json
{
  "response_text": "string",
  "conversation_id": "string",
  "message_type": "text|image_text|image_only",
  "generated_images": ["base64 strings"],
  "metadata": {}
}
```

## Phase 4: Best Practices Applied

### Code Quality
- [x] Type hints throughout
- [x] Docstrings for all public methods
- [x] Error handling with custom exceptions
- [x] Logging at appropriate levels
- [x] Separation of concerns

### Security
- [x] Input validation
- [x] Image size limits
- [x] Text sanitization
- [ ] Authentication (future)
- [ ] Rate limiting (future)

### Performance
- [x] Browser instance reuse
- [x] Proper resource cleanup
- [x] Configurable timeouts
- [ ] Connection pooling (future)
- [ ] Async operations (future)

## Phase 5: Testing Strategy

### Manual Testing Checklist

1. **Basic Functionality**
   - [ ] Start server
   - [ ] Health check endpoint
   - [ ] Send text message to ChatGPT
   - [ ] Send text message to Gemini
   - [ ] Verify responses

2. **Image Handling**
   - [ ] Send image to ChatGPT
   - [ ] Send image to Gemini
   - [ ] Test image validation
   - [ ] Test image resize

3. **Image Generation Detection**
   - [ ] Request DALL-E generation
   - [ ] Request Imagen generation
   - [ ] Verify image extraction

4. **Error Cases**
   - [ ] Invalid image format
   - [ ] Empty message
   - [ ] Browser not available
   - [ ] Timeout scenarios

### Automated Testing (Future)
- Unit tests for utilities
- Integration tests for API
- End-to-end browser tests

## Phase 6: Deployment Considerations

### Local Development
```bash
pip install -r requirements.txt
python main.py
```

### Production Recommendations

1. **Authentication**: Add API key validation
2. **Rate Limiting**: Prevent abuse
3. **Browser Management**: Pool of browser instances
4. **Persistent Sessions**: Firefox profiles for logged-in state
5. **Monitoring**: Health checks, metrics, alerts
6. **Logging**: Centralized log collection
7. **Containerization**: Docker image
8. **SSL/TLS**: HTTPS via reverse proxy

### Environment Variables
```bash
API_HOST=0.0.0.0
API_PORT=8000
BROWSER_HEADLESS=false
LOG_LEVEL=INFO
CHATGPT_MODEL=gpt-4o
GEMINI_MODEL=gemini-pro
```

## Known Limitations

1. **Login State**: Private mode doesn't persist sessions
   - Solution: Use Firefox profiles in production

2. **UI Changes**: Selectors may break with site updates
   - Solution: Regular maintenance, monitoring

3. **Image Upload**: Complex automation required
   - Current: Simplified implementation
   - Future: Full file upload handling

4. **Rate Limits**: No built-in rate limiting
   - Solution: Add middleware for production

5. **CAPTCHA**: May encounter CAPTCHA challenges
   - Solution: Manual intervention or solving service

## Future Enhancements

- [ ] Multi-conversation support
- [ ] Streaming responses
- [ ] WebSocket support
- [ ] Multiple browser types (Chrome, Edge)
- [ ] Conversation history management
- [ ] Advanced image editing capabilities
- [ ] Voice/audio support
- [ ] Plugin system for new AI services

## Conclusion

This project provides a solid foundation for proxying ChatGPT and Gemini through browser automation. The code follows best practices with clean architecture, proper error handling, and comprehensive documentation. While primarily designed for development and testing, it can be extended for production use with additional security and scalability features.
