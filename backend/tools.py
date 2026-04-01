"""
Tools available for the chatbot model to use.
These tools are executed directly within the app.
"""

import json
from datetime import datetime
from typing import Any, Dict


# Define available tools that Claude can use
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Timezone (e.g., 'UTC', 'EST', 'PST'). Defaults to UTC if not provided."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform mathematical calculations",
            "parameters": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "description": "The mathematical operation: 'add', 'subtract', 'multiply', 'divide', 'power', 'sqrt'"
                    },
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "The numbers to perform the operation on"
                    }
                },
                "required": ["operation", "numbers"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search for information on the web (simulated)",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City name or location"
                    }
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Get current stock price for a ticker symbol",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol (e.g., 'AAPL', 'GOOGL')"
                    }
                },
                "required": ["ticker"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "text_analysis",
            "description": "Analyze text (word count, character count, etc.)",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text to analyze"
                    },
                    "analysis_type": {
                        "type": "string",
                        "description": "Type of analysis: 'word_count', 'char_count', 'sentence_count', 'all'"
                    }
                },
                "required": ["text", "analysis_type"]
            }
        }
    }
]


def get_current_time(timezone: str = "UTC") -> Dict[str, Any]:
    """Get current date and time."""
    now = datetime.now()
    return {
        "current_time": now.isoformat(),
        "timezone": timezone,
        "formatted": now.strftime("%A, %B %d, %Y at %I:%M %p")
    }


def calculator(operation: str, numbers: list) -> Dict[str, Any]:
    """Perform mathematical calculations."""
    try:
        if operation == "add":
            result = sum(numbers)
        elif operation == "subtract":
            result = numbers[0] - sum(numbers[1:])
        elif operation == "multiply":
            result = 1
            for n in numbers:
                result *= n
        elif operation == "divide":
            result = numbers[0]
            for n in numbers[1:]:
                if n == 0:
                    return {"error": "Division by zero"}
                result /= n
        elif operation == "power":
            if len(numbers) != 2:
                return {"error": "Power operation requires exactly 2 numbers"}
            result = numbers[0] ** numbers[1]
        elif operation == "sqrt":
            if len(numbers) != 1:
                return {"error": "Square root requires exactly 1 number"}
            if numbers[0] < 0:
                return {"error": "Cannot calculate square root of negative number"}
            result = numbers[0] ** 0.5
        else:
            return {"error": f"Unknown operation: {operation}"}
        
        return {
            "operation": operation,
            "numbers": numbers,
            "result": result
        }
    except Exception as e:
        return {"error": str(e)}


def search_web(query: str) -> Dict[str, Any]:
    """Simulate web search (returns mock data)."""
    mock_results = {
        "python": {
            "results": [
                {"title": "Python Official Website", "url": "https://python.org", "snippet": "Python is a high-level programming language."},
                {"title": "Python Documentation", "url": "https://docs.python.org", "snippet": "Official Python documentation and tutorials."}
            ]
        },
        "weather": {
            "results": [
                {"title": "Weather.com", "url": "https://weather.com", "snippet": "Check current weather conditions worldwide."},
                {"title": "OpenWeatherMap", "url": "https://openweathermap.org", "snippet": "Real-time weather data API."}
            ]
        }
    }
    
    query_lower = query.lower()
    if query_lower in mock_results:
        return {"query": query, "results": mock_results[query_lower]}
    else:
        return {
            "query": query,
            "results": [
                {
                    "title": f"Search results for '{query}'",
                    "url": f"https://google.com/search?q={query.replace(' ', '+')}",
                    "snippet": f"This is a simulated search result. No actual web search implemented yet."
                }
            ]
        }


def get_weather(location: str) -> Dict[str, Any]:
    """Get weather information (simulated)."""
    weather_data = {
        "new york": {"temp": 72, "condition": "Partly Cloudy", "humidity": 65},
        "london": {"temp": 61, "condition": "Rainy", "humidity": 80},
        "tokyo": {"temp": 78, "condition": "Sunny", "humidity": 55},
        "sydney": {"temp": 75, "condition": "Clear", "humidity": 50}
    }
    
    location_lower = location.lower()
    if location_lower in weather_data:
        data = weather_data[location_lower]
        return {
            "location": location,
            "temperature_f": data["temp"],
            "condition": data["condition"],
            "humidity": data["humidity"]
        }
    else:
        return {
            "location": location,
            "temperature_f": 70,
            "condition": "Unknown",
            "humidity": 50,
            "note": "No real weather API connected, returning default data"
        }


def get_stock_price(ticker: str) -> Dict[str, Any]:
    """Get stock price (simulated)."""
    stock_data = {
        "aapl": {"price": 192.50, "change": 2.15},
        "googl": {"price": 145.30, "change": -1.50},
        "msft": {"price": 424.60, "change": 3.25},
        "tsla": {"price": 238.45, "change": -2.80}
    }
    
    ticker_lower = ticker.lower()
    if ticker_lower in stock_data:
        data = stock_data[ticker_lower]
        return {
            "ticker": ticker.upper(),
            "price": data["price"],
            "change": data["change"],
            "change_percent": (data["change"] / data["price"] * 100)
        }
    else:
        return {
            "ticker": ticker.upper(),
            "error": "Stock data not available",
            "note": "Try AAPL, GOOGL, MSFT, or TSLA for simulated data"
        }


def text_analysis(text: str, analysis_type: str) -> Dict[str, Any]:
    """Analyze text properties."""
    word_count = len(text.split())
    char_count = len(text)
    sentence_count = len([s for s in text.split('.') if s.strip()])
    
    result = {"text_sample": text[:50] + "..." if len(text) > 50 else text}
    
    if analysis_type == "word_count":
        result["word_count"] = word_count
    elif analysis_type == "char_count":
        result["character_count"] = char_count
    elif analysis_type == "sentence_count":
        result["sentence_count"] = sentence_count
    elif analysis_type == "all":
        result["word_count"] = word_count
        result["character_count"] = char_count
        result["sentence_count"] = sentence_count
    else:
        result["error"] = f"Unknown analysis type: {analysis_type}"
    
    return result


# Tool execution dispatcher
TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "calculator": calculator,
    "search_web": search_web,
    "get_weather": get_weather,
    "get_stock_price": get_stock_price,
    "text_analysis": text_analysis
}


def execute_tool(tool_name: str, tool_input: Dict[str, Any]) -> Dict[str, Any]:
    """Execute a tool by name with the given input."""
    if tool_name not in TOOL_FUNCTIONS:
        return {"error": f"Tool '{tool_name}' not found"}
    
    try:
        tool_func = TOOL_FUNCTIONS[tool_name]
        result = tool_func(**tool_input)
        return result
    except TypeError as e:
        return {"error": f"Invalid arguments for {tool_name}: {str(e)}"}
    except Exception as e:
        return {"error": f"Tool execution failed: {str(e)}"}
