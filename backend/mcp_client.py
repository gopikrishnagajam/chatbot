#!/usr/bin/env python3
"""
MCP Client for Chatbot

This client communicates with the MCP server via JSON-RPC over stdio.
"""

import json
import subprocess
import sys
from typing import Dict, Any, List, Optional
import asyncio
from concurrent.futures import ThreadPoolExecutor
import threading
import time


class MCPClient:
    """MCP client that communicates with the MCP server via stdio."""

    def __init__(self, server_script: str):
        self.server_script = server_script
        self.process: Optional[subprocess.Popen] = None
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.lock = threading.Lock()
        self.next_id = 1

    def start_server(self):
        """Start the MCP server process."""
        try:
            print(f"[CLIENT] Starting MCP server: {self.server_script}", file=sys.stderr)
            self.process = subprocess.Popen(
                [sys.executable, self.server_script],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            # Give server time to start
            time.sleep(0.5)
            print("[CLIENT] MCP server started", file=sys.stderr)
        except Exception as e:
            raise RuntimeError(f"Failed to start MCP server: {e}")

    def stop_server(self):
        """Stop the MCP server process."""
        if self.process:
            try:
                print("[CLIENT] Stopping MCP server...", file=sys.stderr)
                self.process.terminate()
                self.process.wait(timeout=5)
                print("[CLIENT] MCP server stopped", file=sys.stderr)
            except subprocess.TimeoutExpired:
                print("[CLIENT] Killing MCP server (timeout)", file=sys.stderr)
                self.process.kill()
            except Exception as e:
                print(f"[CLIENT] Error stopping server: {e}", file=sys.stderr)
            finally:
                self.process = None

    def _send_request(self, method: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Send a JSON-RPC request to the server and get response."""
        if not self.process:
            raise RuntimeError("MCP server not started")

        request_id = self.next_id
        self.next_id += 1

        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method
        }
        if params:
            request["params"] = params

        request_json = json.dumps(request) + "\n"

        print(f"[CLIENT] Sending request (id={request_id}): {method}", file=sys.stderr)

        with self.lock:
            try:
                # Send request
                self.process.stdin.write(request_json)
                self.process.stdin.flush()
                print(f"[CLIENT] Request sent: {request_json.strip()}", file=sys.stderr)

                # Read response
                response_line = self.process.stdout.readline().strip()
                if not response_line:
                    raise RuntimeError("No response from MCP server")

                print(f"[CLIENT] Raw response: {response_line}", file=sys.stderr)
                response = json.loads(response_line)
                print(f"[CLIENT] Parsed response (id={request_id}): {json.dumps(response, indent=2)}", file=sys.stderr)

                # Check for JSON-RPC errors
                if "error" in response:
                    error_msg = response["error"].get("message", "Unknown error")
                    raise RuntimeError(f"MCP server error: {error_msg}")

                return response.get("result", {})

            except Exception as e:
                print(f"[CLIENT] Communication error: {e}", file=sys.stderr)
                raise RuntimeError(f"MCP communication error: {e}")

    async def list_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools from the server."""
        try:
            print("[CLIENT] Requesting tool list...", file=sys.stderr)
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(self.executor, self._send_request, "tools/list")
            tools = result.get("tools", [])
            print(f"[CLIENT] Received {len(tools)} tools", file=sys.stderr)
            return tools
        except Exception as e:
            print(f"[CLIENT] Error listing tools: {e}", file=sys.stderr)
            return []

    async def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the server."""
        params = {
            "name": name,
            "arguments": arguments
        }
        print(f"[CLIENT] Calling tool: {name}", file=sys.stderr)
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(self.executor, self._send_request, "tools/call", params)
            print(f"[CLIENT] Tool result: {result}", file=sys.stderr)
            return result
        except Exception as e:
            print(f"[CLIENT] Error calling tool: {e}", file=sys.stderr)
            return {"error": str(e)}

    def __enter__(self):
        self.start_server()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop_server()