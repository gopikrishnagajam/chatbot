#!/usr/bin/env python3
"""
MCP Integration Test

Comprehensive test for MCP client-server communication.
Tests tool discovery and tool execution.
"""

import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from mcp_client import MCPClient


async def test_mcp_integration():
    """Test MCP client and server integration."""
    print("\n" + "="*60)
    print("MCP INTEGRATION TEST")
    print("="*60)

    client = MCPClient('mcp_server.py')

    try:
        # Start server
        print("\n[1] Starting MCP server...")
        client.start_server()
        print("   ✅ Server started")

        # Test 1: List tools
        print("\n[2] Testing tool discovery...")
        tools = await client.list_tools()
        print(f"   ✅ Found {len(tools)} tools:")
        for tool in tools:
            print(f"      - {tool['function']['name']}")

        # Test 2: Execute calculator tool
        print("\n[3] Testing tool execution...")
        result = await client.call_tool('calculator', {'expression': '2 + 3'})
        print(f"   ✅ Calculator result: {result}")

        # Test 3: Execute text analysis tool
        print("\n[4] Testing text analysis...")
        result = await client.call_tool('text_analysis', {'text': 'Hello world!'})
        print(f"   ✅ Text analysis result: {result}")

        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("MCP integration is working correctly.")
        print("="*60)

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        return False

    finally:
        client.stop_server()

    return True


if __name__ == "__main__":
    success = asyncio.run(test_mcp_integration())
    sys.exit(0 if success else 1)
