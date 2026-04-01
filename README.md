# AI Chatbot with Model Context Protocol (MCP)

A modern web-based AI chatbot that leverages the **Model Context Protocol (MCP)** for modular, scalable tool management. Built with Python Flask backend and OpenRouter API for accessing multiple AI models.

## 🏗️ Architecture Overview

### Traditional vs MCP Architecture

**Before (Monolithic):**
```
┌─────────────────────────────┐
│        Chatbot App          │
│  ┌─────────────────────┐    │
│  │    AI Model Logic   │    │
│  └─────────────────────┘    │
│  ┌─────────────────────┐    │
│  │       Tools         │    │
│  │ (calculator, search │    │
│  │  weather, etc.)     │    │
│  └─────────────────────┘    │
└─────────────────────────────┘
```
*Tools tightly coupled with app code*

**After (MCP-Based):**
```
┌─────────────────┐    JSON-RPC (stdio)    ┌─────────────────┐
│  Chatbot App    │  ←─────────────────→  │   MCP Server    │
│ (MCP Client)    │                        │ (Tool Provider) │
└─────────────────┘                        └─────────────────┘
       │                                           │
       ├─ Web Interface                            ├─ Tool Execution
       ├─ AI Model Integration                     ├─ Tool Discovery
       └─ Conversation Management                  └─ Isolated Runtime
```

## 🤖 What is MCP (Model Context Protocol)?

The **Model Context Protocol** is an open standard developed by Anthropic that enables AI models to securely and efficiently interact with external tools and data sources. It provides a standardized way for AI applications to discover, access, and execute tools without hardcoding them into the application.

### Key MCP Concepts

- **MCP Server**: Hosts and executes tools, responds to client requests
- **MCP Client**: Discovers tools and requests their execution
- **Tools**: Reusable functions that provide specific capabilities
- **JSON-RPC 2.0**: Standard protocol for client-server communication

## 🎯 Why Use MCP?

### Benefits for AI Applications

#### **1. Modularity & Separation of Concerns**
- **Tools are independent** of AI model logic
- **Easier maintenance** - update tools without touching AI code
- **Language agnostic** - tools can be written in any language
- **Reusable components** - same tools work across different AI apps

#### **2. Scalability & Performance**
- **Tool servers can scale independently** from AI servers
- **Load balancing** - distribute tool execution across multiple servers
- **Resource isolation** - tool failures don't crash the main app
- **Concurrent execution** - multiple tools can run simultaneously

#### **3. Security & Safety**
- **Tool sandboxing** - tools run in isolated processes
- **Access control** - centralized permission management
- **Audit trails** - track tool usage and performance
- **Safe execution** - prevent malicious tool behavior

#### **4. Development Velocity**
- **Parallel development** - frontend, AI, and tools can be developed separately
- **Rapid prototyping** - add new tools without app redeployment
- **Testing isolation** - test tools independently from AI logic
- **Version management** - update tools without breaking compatibility

#### **5. Future-Proof Architecture**
- **Multi-model support** - same tools work with Claude, GPT, Gemini, etc.
- **Cross-platform** - tools work on any OS/architecture
- **API evolution** - MCP standard ensures long-term compatibility
- **Ecosystem growth** - tap into growing MCP tool ecosystem

### Industry Standards & Adoption

MCP is becoming the **standard protocol** for AI tool integration:

- **Developed by Anthropic** (creators of Claude)
- **Open standard** - anyone can implement MCP servers/clients
- **Growing ecosystem** - tools for databases, APIs, file systems, etc.
- **Cross-platform** - works on any operating system
- **Language agnostic** - implementations in Python, JavaScript, Go, Rust, etc.

## 📁 Project Structure

```
chatbot/
├── backend/
│   ├── app.py              # Flask web server (MCP Client)
│   ├── mcp_server.py      # MCP server (Tool execution)
│   ├── mcp_client.py       # MCP client library (Communication)
│   ├── tools.py            # Tool definitions & implementations
│   ├── test_mcp.py         # MCP integration tests
│   ├── requirements.txt    # Python dependencies
│   ├── .env               # API keys (create from .env.example)
│   └── .env.example       # Environment template
├── frontend/
│   └── index.html         # Web chat interface
└── README.md              # This file
```

## 🛠️ Available Tools

The MCP server dynamically exposes these tools to AI models:

| Tool | Description | Parameters |
|------|-------------|------------|
| `get_current_time` | Get current date/time | None |
| `calculator` | Math operations | `expression` (string) |
| `search_web` | Web search | `query` (string) |
| `get_weather` | Weather data | `location` (string) |
| `get_stock_price` | Stock prices | `symbol` (string) |
| `text_analysis` | Text analytics | `text` (string) |

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenRouter API key (free tier available)

### 1. Get API Key
1. Visit [OpenRouter.ai](https://openrouter.ai)
2. Create free account
3. Get API key (starts with `sk-or-v1-`)
4. You get **free credits** for various models

### 2. Setup Backend
```bash
cd backend

# Copy environment template
cp .env.example .env

# Edit .env and add your API key
# OPENROUTER_API_KEY=sk-or-v1-...

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the Application
```bash
# Start the complete system (Flask + MCP server)
python app.py
```

**What happens on startup:**
1. Flask server starts on `http://localhost:5000`
2. MCP server starts as subprocess
3. Client queries server for available tools
4. System ready for chat requests

### 4. Access Web Interface
- Open `http://localhost:5000` in browser
- Or serve frontend separately:
```bash
cd frontend
python -m http.server 8000
# Visit http://localhost:8000
```

## 🔄 How MCP Communication Works

### Initialization Phase
```
1. User runs: python app.py
2. app.py spawns mcp_server.py subprocess
3. Client → Server: {"jsonrpc": "2.0", "method": "tools/list"}
4. Server → Client: {"result": [tool1, tool2, ...]}
5. Client passes tools to AI model
```

### Chat Interaction Phase
```
User: "What's 15 + 27?"

1. Flask app → OpenRouter API (includes tool list)
2. Claude analyzes: "Need calculator tool"
3. Claude → Flask: {"tool_call": "calculator", "args": {"expression": "15+27"}}
4. Flask → MCP Server: {"method": "tools/call", "params": {...}}
5. MCP Server executes calculator(15+27) → returns 42
6. Flask → Claude: "Tool result: 42"
7. Claude → User: "15 + 27 equals 42"
```

## 🧪 Testing

### Run MCP Integration Test
```bash
cd backend
python test_mcp.py
```

This tests:
- ✅ Server startup
- ✅ Tool discovery
- ✅ Tool execution
- ✅ Error handling

### Manual Testing
```bash
# Start server
python app.py

# In another terminal, test directly
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Calculate 10 * 5", "session_id": "test"}'
```

## 🛠️ Adding New Tools

### 1. Define Tool Schema
Add to `TOOLS` list in `tools.py`:
```python
{
    "type": "function",
    "function": {
        "name": "my_new_tool",
        "description": "What this tool does",
        "parameters": {
            "type": "object",
            "properties": {
                "param1": {"type": "string", "description": "Parameter description"},
                "param2": {"type": "number", "description": "Another parameter"}
            },
            "required": ["param1"]
        }
    }
}
```

### 2. Implement Tool Function
Add function to `tools.py`:
```python
def my_new_tool(param1: str, param2: int = 0) -> Dict[str, Any]:
    """Implement your tool logic here."""
    # Your code here
    return {"result": "success", "data": "..."}
```

### 3. Register Tool
Add to `TOOL_FUNCTIONS` dict:
```python
TOOL_FUNCTIONS = {
    "my_new_tool": my_new_tool,
    # ... existing tools
}
```

**That's it!** Tool is automatically available to AI models without restarting.

## 🔍 Debugging

### View MCP Communication
```bash
# See client-server communication
python app.py 2>&1 | grep -E "\[CLIENT\]|\[SERVER\]"
```

### Test Server Directly
```bash
# Terminal 1: Start MCP server
python mcp_server.py

# Terminal 2: Send JSON-RPC request
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}' | python mcp_server.py
```

### Common Issues
- **Server won't start**: Check Python path and imports
- **Tools not found**: Verify `tools.py` syntax
- **Communication errors**: Check JSON-RPC message format
- **AI not using tools**: Ensure tools are passed to model correctly

## 📡 API Endpoints

### Chat
```http
POST /api/chat
Content-Type: application/json

{
  "message": "Hello, calculate 2+2",
  "session_id": "user-session-123"
}
```

### Get History
```http
GET /api/history?session_id=user-session-123
```

### Clear History
```http
POST /api/clear
Content-Type: application/json

{
  "session_id": "user-session-123"
}
```

## 🔒 Security Considerations

- **API Keys**: Store securely in environment variables
- **Input Validation**: Validate all tool parameters
- **Rate Limiting**: Implement request rate limits
- **Access Control**: Add authentication for production use
- **Tool Permissions**: Implement tool-level access control

## 🚀 Production Deployment

### Environment Setup
```bash
# Use production WSGI server
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Or use Docker
docker build -t chatbot .
docker run -p 5000:5000 chatbot
```

### Scaling Considerations
- **MCP Server**: Can run on separate infrastructure
- **Load Balancer**: Distribute requests across multiple instances
- **Database**: Add persistent storage for conversations
- **Monitoring**: Add logging and metrics collection

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-tool`
3. Add tool to `tools.py`
4. Test with `python test_mcp.py`
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🙏 Acknowledgments

- **Anthropic** for developing the Model Context Protocol
- **OpenRouter** for providing free AI model access
- **Flask** community for the excellent web framework

---

**Ready to build AI applications with MCP?** This architecture scales from prototype to production while keeping your tools modular and maintainable! 🚀

## How It Works (Original Flow)

1. User types a message in the web UI
2. Frontend sends message to Python backend via HTTP
3. Backend stores message in conversation history
4. Backend queries MCP server for tools
5. Backend calls OpenRouter API with Claude Sonnet model + tools
6. Claude sees tools and uses them if needed
7. Backend calls MCP server to execute tools
8. OpenRouter returns response with tool results
9. Backend stores response and sends back to frontend
7. Frontend displays the response

## Available Free Models

OpenRouter offers various free models you can try:
- `anthropic/claude-3.5-sonnet:beta` (recommended)
- `meta-llama/llama-3.1-8b-instruct:free`
- `microsoft/wizardlm-2-8x22b:free`
- `google/gemma-7b-it:free`

To change models, edit the `model` field in `app.py`.

This demonstrates the **basic request/response flow** before adding tools or MCP.
