import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from dotenv import load_dotenv
from mcp_client import MCPClient
import json
import asyncio
import atexit

load_dotenv()

app = Flask(__name__)
CORS(app)

# MCP Client setup
mcp_client = MCPClient("mcp_server.py")
mcp_client.start_server()

# Register cleanup function
atexit.register(mcp_client.stop_server)

# Get tools from MCP server
try:
    TOOLS = asyncio.run(mcp_client.list_tools())
    print(f"Loaded {len(TOOLS)} tools from MCP server")
except Exception as e:
    print(f"Failed to load tools from MCP server: {e}")
    TOOLS = []

# OpenRouter API configuration
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "anthropic/claude-3.5-sonnet:beta")  # Default model

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY environment variable not set. Please add it to .env file.")

# Store conversation history per session
conversations = {}

# Maximum tool calls per request to prevent infinite loops
MAX_TOOL_CALLS = 5


def call_claude_api(messages):
    """Call the Claude API with messages and tool support."""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "Simple Chat App with Tools"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": TOOLS,
        "max_tokens": 2048,
        "temperature": 0.7
    }

    response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload)
    
    # Better error logging
    if response.status_code != 200:
        print(f"API Error Status: {response.status_code}")
        print(f"API Error Response: {response.text}")
        response.raise_for_status()
    
    result = response.json()
    
    # Debug: Print full message structure
    print(f"\n🔍 Full API Message Structure:")
    print(f"   {json.dumps(result['choices'][0]['message'], indent=2)}")
    
    return result


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle chat messages with tool calling support."""
    data = request.json
    user_message = data.get("message")
    session_id = data.get("session_id", "default")
    
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
    print(f"\n{'='*60}")
    print(f"📨 User Message: {user_message}")
    print(f"Session ID: {session_id}")
    print(f"{'='*60}")
    
    # Initialize conversation history for this session if not exists
    if session_id not in conversations:
        conversations[session_id] = []
    
    # Add user message to history
    conversations[session_id].append({
        "role": "user",
        "content": user_message
    })
    
    try:
        # Tool calling loop
        tool_calls_made = 0
        final_response = None
        
        while tool_calls_made < MAX_TOOL_CALLS:
            # Call Claude API
            api_response = call_claude_api(conversations[session_id])
            
            choice = api_response["choices"][0]
            message = choice["message"]
            
            # Extract content and tool calls
            content = message.get("content", "")
            tool_calls = message.get("tool_calls", [])
            
            print(f"\n🤖 API Response received")
            print(f"   Content length: {len(content) if content else 0}")
            print(f"   Tool calls in response: {len(tool_calls)}")
            
            # Check if there are tool calls
            if tool_calls:
                # Add assistant message to history (with tool calls)
                conversations[session_id].append({
                    "role": "assistant",
                    "content": content if content else ""
                })
                
                # Process each tool call
                for idx, tool_call in enumerate(tool_calls, 1):
                    tool_name = tool_call["function"]["name"]
                    tool_input = tool_call["function"]["arguments"]
                    
                    # Parse if arguments is a string
                    if isinstance(tool_input, str):
                        tool_input = json.loads(tool_input)
                    
                    print(f"\n🔧 Tool Call #{idx}")
                    print(f"   Tool: {tool_name}")
                    print(f"   Input: {tool_input}")
                    
                    # Execute the tool via MCP
                    tool_result = asyncio.run(mcp_client.call_tool(tool_name, tool_input))
                    
                    # Handle errors from tool execution
                    if "error" in tool_result:
                        print(f"   Error: {tool_result['error']}")
                    else:
                        print(f"   Result: {tool_result}")
                    
                    # Add tool result to history
                    conversations[session_id].append({
                        "role": "user",
                        "content": json.dumps({
                            "type": "tool_result",
                            "tool_name": tool_name,
                            "result": tool_result
                        })
                    })
                    
                    tool_calls_made += 1
                
                print(f"\n⏱️  Total tools called so far: {tool_calls_made}")
                continue
            
            # Model finished (no more tool calls)
            if content:
                final_response = content
            else:
                final_response = "I've completed processing your request."
            
            print(f"\n✅ Model finished (no more tool calls)")
            print(f"   Final response: {final_response[:100]}..." if len(final_response) > 100 else f"   Final response: {final_response}")
            
            # Add assistant response to history
            conversations[session_id].append({
                "role": "assistant",
                "content": final_response
            })
            
            break
        
        if final_response is None:
            final_response = "Reached tool call limit. Please try again."
        
        print(f"\n📊 Summary:")
        print(f"   Total tools called: {tool_calls_made}")
        print(f"   Session ID: {session_id}")
        print(f"{'='*60}\n")
        
        return jsonify({
            "message": final_response,
            "session_id": session_id,
            "tool_calls": tool_calls_made
        }), 200

    except requests.exceptions.RequestException as e:
        print(f"\n❌ API Request Error: {str(e)}")
        print(f"{'='*60}\n")
        return jsonify({"error": f"API request failed: {str(e)}"}), 500
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print(f"{'='*60}\n")
        return jsonify({"error": str(e)}), 500


@app.route("/api/history", methods=["GET"])
def get_history():
    """Get conversation history for a session."""
    session_id = request.args.get("session_id", "default")
    
    if session_id in conversations:
        return jsonify({"history": conversations[session_id]}), 200
    else:
        return jsonify({"history": []}), 200


@app.route("/api/clear", methods=["POST"])
def clear_history():
    """Clear conversation history for a session."""
    data = request.json
    session_id = data.get("session_id", "default")
    
    if session_id in conversations:
        del conversations[session_id]
    
    return jsonify({"message": "History cleared"}), 200


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
