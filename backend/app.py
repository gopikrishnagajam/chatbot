import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# OpenRouter API configuration
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "anthropic/claude-3.5-sonnet:beta")  # Default model

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY environment variable not set. Please add it to .env file.")

# Store conversation history per session
conversations = {}


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle chat messages and return Claude responses."""
    data = request.json
    user_message = data.get("message")
    session_id = data.get("session_id", "default")
    
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
    # Initialize conversation history for this session if not exists
    if session_id not in conversations:
        conversations[session_id] = []
    
    # Add user message to history
    conversations[session_id].append({
        "role": "user",
        "content": user_message
    })
    
    try:
        # Call OpenRouter API with Claude Sonnet 4 (free tier)
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5000",  # Optional, for rankings
            "X-Title": "Simple Chat App"  # Optional, for rankings
        }

        payload = {
            "model": MODEL_NAME,
            "messages": conversations[session_id],
            "max_tokens": 1024,
            "temperature": 0.7
        }

        response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload)
        response.raise_for_status()

        data = response.json()
        assistant_message = data["choices"][0]["message"]["content"]

        # Add assistant response to history
        conversations[session_id].append({
            "role": "assistant",
            "content": assistant_message
        })

        return jsonify({
            "message": assistant_message,
            "session_id": session_id
        }), 200

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"API request failed: {str(e)}"}), 500
    except Exception as e:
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
