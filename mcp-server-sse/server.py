#!/usr/bin/env python3
"""
MCP Server with SSE transport.
Works with: ChatGPT MCP Apps, web clients

Run with:
    python server.py
    # Server runs on http://localhost:8001
"""

import sys
import json
import asyncio

# Add parent directory to path for shared imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
import uvicorn

from shared.products import PRODUCTS, CATEGORIES, search_products, get_by_category, get_menu

app = FastAPI(title="Food Products MCP Server (SSE)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MCP Tool definitions
TOOLS = [
    {
        "name": "search_products",
        "description": "Search for food products by name or keyword",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search term like 'pizza' or 'veggie'"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "get_products_by_category",
        "description": "Get all products in a category. Categories: pizza, burgers, salads, sides, drinks, desserts",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {"type": "string", "enum": CATEGORIES}
            },
            "required": ["category"]
        }
    },
    {
        "name": "get_menu",
        "description": "Get the full menu with all products",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    }
]


def execute_tool(name: str, arguments: dict) -> str:
    """Execute a tool and return JSON result."""
    if name == "search_products":
        results = search_products(arguments.get("query", ""))
        return json.dumps({"results": results, "count": len(results)})
    
    elif name == "get_products_by_category":
        results = get_by_category(arguments.get("category", ""))
        return json.dumps({"products": results, "count": len(results)})
    
    elif name == "get_menu":
        menu = get_menu()
        return json.dumps({"menu": menu, "total_items": len(PRODUCTS)})
    
    return json.dumps({"error": f"Unknown tool: {name}"})


def create_response(msg_id, result):
    """Create JSON-RPC response."""
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


async def handle_mcp_message(message: dict) -> dict:
    """Handle incoming MCP JSON-RPC messages."""
    method = message.get("method", "")
    msg_id = message.get("id")
    params = message.get("params", {})
    
    print(f"📥 MCP Request: {method}")
    
    if method == "initialize":
        return create_response(msg_id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "food-products", "version": "1.0.0"}
        })
    
    elif method == "tools/list":
        return create_response(msg_id, {"tools": TOOLS})
    
    elif method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments", {})
        print(f"🔧 Tool call: {tool_name}({tool_args})")
        result = execute_tool(tool_name, tool_args)
        return create_response(msg_id, {"content": [{"type": "text", "text": result}]})
    
    elif method == "notifications/initialized":
        return None
    
    return create_response(msg_id, {"error": f"Unknown method: {method}"})


@app.get("/sse")
async def sse_endpoint(request: Request):
    """SSE endpoint for MCP communication."""
    async def event_generator():
        yield {"event": "open", "data": ""}
        while True:
            if await request.is_disconnected():
                break
            await asyncio.sleep(30)
            yield {"event": "ping", "data": ""}
    return EventSourceResponse(event_generator())


@app.post("/sse")
async def sse_post(request: Request):
    """Handle MCP messages via POST."""
    body = await request.json()
    response = await handle_mcp_message(body)
    return response if response else {"status": "ok"}


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "server": "food-products-mcp", "transport": "sse"}


if __name__ == "__main__":
    print("Starting MCP server (SSE) on http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
