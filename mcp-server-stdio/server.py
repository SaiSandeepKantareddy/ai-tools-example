#!/usr/bin/env python3
"""
MCP Server with stdio transport.
Works with: Claude Desktop, Windsurf, MCP Inspector

Run with:
    npx @modelcontextprotocol/inspector python server.py
"""

import sys
import json
import asyncio

# Add parent directory to path for shared imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from shared.products import PRODUCTS, CATEGORIES, search_products, get_by_category, get_menu

server = Server("food-products")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """Return available tools."""
    return [
        Tool(
            name="search_products",
            description="Search for food products by name or keyword. Use this when user asks about specific food items.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search term (e.g., 'pizza', 'burger', 'vegetarian')"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_products_by_category",
            description="Get all products in a specific category. Categories: pizza, burgers, salads, sides, drinks, desserts",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Category name",
                        "enum": CATEGORIES
                    }
                },
                "required": ["category"]
            }
        ),
        Tool(
            name="get_menu",
            description="Get the complete menu with all products organized by category",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Execute a tool and return results."""
    
    if name == "search_products":
        results = search_products(arguments.get("query", ""))
        return [TextContent(type="text", text=json.dumps({"results": results, "count": len(results)}))]
    
    elif name == "get_products_by_category":
        results = get_by_category(arguments.get("category", ""))
        return [TextContent(type="text", text=json.dumps({"products": results, "count": len(results)}))]
    
    elif name == "get_menu":
        menu = get_menu()
        return [TextContent(type="text", text=json.dumps({"menu": menu, "total_items": len(PRODUCTS)}))]
    
    return [TextContent(type="text", text=json.dumps({"error": f"Unknown tool: {name}"}))]


async def main():
    """Run the MCP server with stdio transport."""
    print("Starting MCP server (stdio)...", file=sys.stderr)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
