# BC Card Chatbot System

A RAG-powered chatbot system for BC Card terms of service using Python, FastAPI, and OpenAI GPT API.

## Features

- **REST API Server**: FastAPI-based API for client communication
- **RAG Architecture**: Retrieval-Augmented Generation for accurate responses
- **OpenAI Integration**: GPT-3.5/4 integration with easy migration path to local LLMs
- **Document Processing**: Automatic markdown document processing and vectorization
- **Session Management**: Conversation history tracking
- **Extensible Design**: Abstract LLM interface for easy provider switching

## Project Structure

```
bc_card_chatbot/
├── app/
│   ├── api/                 # FastAPI routes and endpoints
│   ├── core/                # Core business logic (RAG, LLM interfaces)
│   ├── models/              # Pydantic models
│   ├── services/            # Service layer
│   └── utils/               # Utility functions
├── config/                  # Configuration management
├── documents/
│   └── bc_card/            # BC Card documents directory (place BC카드.md here)
├── scripts/                # Setup and utility scripts
└── tests/                  # Test files
```

## Setup Instructions

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\\Scripts\\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and add your OpenAI API key
OPENAI_API_KEY=your_api_key_here
```

### 3. Add Documents

Place your `BC카드.md` file in the `documents/bc_card/` directory.

### 4. Initialize System

```bash
# Run setup script to process documents
python scripts/setup.py
```

### 5. Start Server

```bash
# Start the FastAPI server
python main.py
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check
- **GET** `/health` - System health status

### Chat
- **POST** `/api/v1/chat` - Send chat message
  ```json
  {
    "message": "BC카드 연회비는 얼마인가요?",
    "session_id": "optional-session-id"
  }
  ```

### Document Management
- **POST** `/api/v1/documents/reindex` - Reindex documents

### Session Management
- **GET** `/api/v1/sessions/{session_id}` - Get session info

## LLM Provider Migration

The system uses an abstract `LLMInterface` that makes it easy to switch from OpenAI to local LLMs:

1. **Current**: Uses `OpenAIProvider` class
2. **Future**: Implement `LocalLLMProvider` class
3. **Switch**: Update service initialization in `ChatService`

Example local LLM integration:
```python
# In app/core/llm_interface.py
class LocalLLMProvider(LLMInterface):
    def __init__(self, model_path: str):
        # Initialize your local model (e.g., Ollama, llama.cpp, etc.)
        pass
    
    async def generate_response(self, messages, **kwargs):
        # Implement local inference
        pass
```

## Development

### Adding New Features
1. Models: Add Pydantic models in `app/models/`
2. Routes: Add API endpoints in `app/api/routes.py`
3. Services: Add business logic in `app/services/`
4. Core: Add core functionality in `app/core/`

### Testing
```bash
# Run tests (when implemented)
pytest tests/
```

## Configuration Options

Key settings in `config/settings.py`:

- `chunk_size`: Document chunk size for RAG (default: 1000)
- `chunk_overlap`: Chunk overlap for context preservation (default: 200)
- `max_tokens`: Maximum response tokens (default: 4000)
- `temperature`: LLM response creativity (default: 0.7)

## Monitoring and Logs

The system uses structured logging. Check logs for:
- Document processing status
- Query processing
- Error tracking
- Performance metrics

## Security Considerations

- Store API keys in environment variables
- Configure CORS appropriately for production
- Add rate limiting for production deployment
- Validate and sanitize user inputs