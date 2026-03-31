# Simple Chat App - OpenRouter Free Models

A simple web-based chat app using Python Flask backend and OpenRouter API for free AI models.

## Project Structure

```
chatbot/
├── backend/           # Python Flask API server
│   ├── app.py        # Main Flask application
│   ├── requirements.txt
│   └── .env          # API key (create from .env.example)
└── frontend/         # Web UI
    └── index.html    # Single HTML file with embedded CSS/JS
```

## Setup

### 1. Get API Key from OpenRouter
- Go to [OpenRouter.ai](https://openrouter.ai)
- Create a free account
- Get your API key (starts with `sk-or-v1-`)
- You get **free credits** to use various models including Claude Sonnet

### 2. Backend Setup

1. Create `.env` file in `backend/` folder:
   ```bash
   cd backend
   cp .env.example .env
   ```

2. Edit `.env` and add your OpenRouter API key:
   ```
   OPENROUTER_API_KEY=sk-or-v1-...
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the server:
   ```bash
   python app.py
   ```
   Server runs on `http://localhost:5000`

### 3. Frontend

- Open `frontend/index.html` in your browser
- Or serve it with a simple HTTP server:
  ```bash
  cd frontend
  python -m http.server 8000
  ```
  Then visit `http://localhost:8000`

## API Endpoints

- `POST /api/chat` - Send message and get response
  ```json
  {
    "message": "Hello",
    "session_id": "session-123"
  }
  ```

- `GET /api/history?session_id=session-123` - Get conversation history

- `POST /api/clear` - Clear conversation history
  ```json
  {
    "session_id": "session-123"
  }
  ```

## How It Works

1. User types a message in the web UI
2. Frontend sends message to Python backend via HTTP
3. Backend stores message in conversation history
4. Backend calls OpenRouter API with Claude Sonnet model (free tier)
5. OpenRouter returns response
6. Backend stores response and sends back to frontend
7. Frontend displays the response

## Available Free Models

OpenRouter offers various free models you can try:
- `anthropic/claude-3.5-sonnet:beta` (recommended)
- `meta-llama/llama-3.1-8b-instruct:free`
- `microsoft/wizardlm-2-8x22b:free`
- `google/gemma-7b-it:free`

To change models, edit the `model` field in `app.py`.

This demonstrates the **basic request/response flow** before adding tools or MCP.
