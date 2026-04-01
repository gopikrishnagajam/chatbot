#!/usr/bin/env python3
"""
MCP Server for Chatbot Tools

This server exposes the chatbot tools via the Model Context Protocol (MCP)
using JSON-RPC over stdio.
"""

import sys
import json
from typing import Dict, Any, Optional
from tools import TOOLS, execute_tool


def handle_tools_list(params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Handle tools/list request."""
    print(f"[SERVER] tools/list called", file=sys.stderr)
    return {
        "tools": TOOLS
    }


def handle_tools_call(params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Handle tools/call request."""
    if not params:
        params = {}
    
    name = params.get("name")
    arguments = params.get("arguments", {})
    
    print(f"[SERVER] tools/call: {name} with args {arguments}", file=sys.stderr)
    try:
        result = execute_tool(name, arguments)
        return result
    except Exception as e:
        print(f"[SERVER] Tool execution error: {str(e)}", file=sys.stderr)
        return {
            "error": {
                "type": "tool_execution_error",
                "message": str(e)
            }
        }


# Method dispatcher
METHODS = {
    "tools/list": handle_tools_list,
    "tools/call": handle_tools_call
}


def process_request(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """Process a JSON-RPC request."""
    jsonrpc_version = request_data.get("jsonrpc", "2.0")
    request_id = request_data.get("id")
    method = request_data.get("method")
    params = request_data.get("params")
    
    print(f"[SERVER] Processing request: method={method}, id={request_id}", file=sys.stderr)
    
    # Build response structure
    response = {
        "jsonrpc": jsonrpc_version,
        "id": request_id
    }
    
    # Call the handler
    if method not in METHODS:
        response["error"] = {
            "code": -32601,
            "message": "Method not found",
            "data": method
        }
        print(f"[SERVER] Method not found: {method}", file=sys.stderr)
    else:
        try:
            handler = METHODS[method]
            result = handler(params)
            response["result"] = result
            print(f"[SERVER] Method executed successfully, result: {result}", file=sys.stderr)
        except Exception as e:
            response["error"] = {
                "code": -32603,
                "message": "Internal error",
                "data": str(e)
            }
            print(f"[SERVER] Method execution error: {str(e)}", file=sys.stderr)
    
    return response


def main():
    """Main server loop reading from stdin and writing to stdout."""
    print("[SERVER] MCP Server started. Listening for requests...", file=sys.stderr)
    
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue

            print(f"[SERVER] Received: {line}", file=sys.stderr)
            
            try:
                # Parse the request
                request_data = json.loads(line)
                
                # Process the request
                response = process_request(request_data)
                
                # Send the response
                response_json = json.dumps(response)
                print(response_json, flush=True)
                print(f"[SERVER] Sent response: {response_json}", file=sys.stderr)

            except json.JSONDecodeError as e:
                print(f"[SERVER] JSON Parse error: {str(e)}", file=sys.stderr)
                # Send error response for invalid JSON
                error_response = {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32700,
                        "message": "Parse error",
                        "data": str(e)
                    },
                    "id": None
                }
                print(json.dumps(error_response), flush=True)

            except Exception as e:
                print(f"[SERVER] Unexpected error: {str(e)}", file=sys.stderr)
                # Send error response for other errors
                error_response = {
                    "jsonrpc": "2.0",
                    "error": {
                        "code": -32603,
                        "message": "Internal error",
                        "data": str(e)
                    },
                    "id": None
                }
                print(json.dumps(error_response), flush=True)
    
    except KeyboardInterrupt:
        print("[SERVER] Server shutting down...", file=sys.stderr)
    except Exception as e:
        print(f"[SERVER] Fatal error: {str(e)}", file=sys.stderr)


if __name__ == "__main__":
    main()