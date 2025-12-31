# Connecting Your Apps to AI: A Complete Primer

> How to integrate custom applications and data with AI models like ChatGPT, Claude, and your own LLMs.

---

## Table of Contents

1. [The Big Question](#the-big-question)
2. [How AI Apps Work (Behind the Scenes)](#how-ai-apps-work)
3. [Three Ways to Connect Your Data to AI](#three-ways-to-connect)
4. [Understanding the Protocols](#understanding-the-protocols)
5. [MCP Deep Dive](#mcp-deep-dive)
6. [Building Your Own AI App](#building-your-own-ai-app)
7. [Comparison: MCP vs OpenAPI vs A2A](#comparison)
8. [When to Use What](#when-to-use-what)
9. [Hands-On Examples](#hands-on-examples)
10. [Glossary](#glossary)

---

## The Big Question

**"Can I connect my own app/data to ChatGPT, Claude, or other AI assistants?"**

**Yes!** There are multiple ways:

| Method | Works With | Difficulty |
|--------|------------|------------|
| ChatGPT Actions (OpenAPI) | ChatGPT Custom GPTs | Medium |
| MCP Server | Claude, Windsurf, ChatGPT | Medium |
| Your Own LLM App | Any LLM (Databricks, OpenAI, etc.) | Higher (but full control) |

---

## How AI Apps Work

When you see apps like Zillow in ChatGPT, here's what's actually happening:

```
┌─────────────────────────────────────────────────────────────────┐
│  User: "Show me houses in Austin under $500k"                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  ChatGPT (the brain):                                           │
│  1. Reads available tool descriptions                           │
│  2. Understands user wants real estate listings                 │
│  3. Decides: "I should call Zillow's search_listings tool"      │
│  4. Generates: search_listings(location="Austin", max_price=500000)
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Zillow's Server:                                               │
│  - Receives the function call                                   │
│  - Queries their database                                       │
│  - Returns listing data                                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  ChatGPT formats the response:                                  │
│  "Here are 5 homes in Austin under $500k..."                    │
└─────────────────────────────────────────────────────────────────┘
```

### The Key Insight

**The AI doesn't have your data built-in.** It reads tool descriptions, understands what each tool does, and calls the right one based on user intent. This is called **Function Calling** or **Tool Use**.

---

## Three Ways to Connect

### 1. ChatGPT Actions (OpenAPI/Swagger)

**What:** REST API with OpenAPI specification  
**Works with:** ChatGPT Custom GPTs  
**How:** Define HTTP endpoints, ChatGPT reads the OpenAPI spec

```python
# FastAPI auto-generates OpenAPI spec
@app.get("/products/{category}")
def get_products(category: str):
    """Get all products in a category like pizza, burgers, etc."""
    return [p for p in PRODUCTS if p["category"] == category]
```

ChatGPT reads the endpoint description and knows when to call it.

### 2. MCP (Model Context Protocol)

**What:** Standardized protocol for AI-to-tool communication  
**Works with:** Claude Desktop, Windsurf, ChatGPT (MCP Apps)  
**How:** Define tools with schemas, server handles requests

```python
TOOLS = [{
    "name": "get_products_by_category",
    "description": "Get products in a category: pizza, burgers, salads...",
    "inputSchema": {
        "type": "object",
        "properties": {"category": {"type": "string"}},
        "required": ["category"]
    }
}]
```

### 3. Your Own LLM App

**What:** Full control - your LLM, your tools, your UI  
**Works with:** Databricks, OpenAI API, Claude API, any LLM  
**How:** Use LangChain or direct function calling

```python
from langchain_databricks import ChatDatabricks
from langchain_core.tools import tool

@tool
def get_products_by_category(category: str) -> str:
    """Get products in a category: pizza, burgers, salads..."""
    return json.dumps([p for p in PRODUCTS if p["category"] == category])

model = ChatDatabricks(endpoint="databricks-claude-3-7-sonnet")
model_with_tools = model.bind_tools([get_products_by_category])
```

---

## Understanding the Protocols

### What is MCP?

**Model Context Protocol** - An open standard (by Anthropic) for connecting AI assistants to external tools and data.

Think of it as a **universal plug** for AI:

```
┌──────────────┐     MCP      ┌──────────────┐
│   Claude     │◄────────────►│  Your Tools  │
│   Windsurf   │              │  Your Data   │
│   ChatGPT    │              │  Your APIs   │
└──────────────┘              └──────────────┘
```

### MCP Transports

| Transport | How it Works | Use Case |
|-----------|--------------|----------|
| **stdio** | Command-line communication (stdin/stdout) | Local apps (Claude Desktop, Windsurf) |
| **SSE** | HTTP Server-Sent Events | Web-based (ChatGPT, remote servers) |
| **Streamable HTTP** | Newer HTTP-based | Future standard |

### What is OpenAPI/Swagger?

A standard for describing REST APIs. ChatGPT Actions use this to understand your API endpoints.

```yaml
paths:
  /products/{category}:
    get:
      summary: Get products by category
      description: Returns all products in the specified category
      parameters:
        - name: category
          in: path
          required: true
          schema:
            type: string
```

### What is A2A?

**Agent-to-Agent Protocol** (by Google) - For AI agents communicating with each other. Different from MCP which is AI-to-tools.

| Protocol | Purpose |
|----------|---------|
| MCP | AI ↔ Tools/Data |
| A2A | AI Agent ↔ AI Agent |
| OpenAPI | Any client ↔ REST API |

---

## MCP Deep Dive

### How MCP Works

```
┌─────────────────────────────────────────────────────────────────┐
│                        MCP FLOW                                 │
└─────────────────────────────────────────────────────────────────┘

1. INITIALIZE
   Client: "Hello, what can you do?"
   Server: "I'm food-products server v1.0, I have tools"

2. LIST TOOLS
   Client: "What tools do you have?"
   Server: [search_products, get_products_by_category, get_menu]

3. CALL TOOL
   Client: "Call get_products_by_category with category=pizza"
   Server: [Margherita Pizza, Pepperoni Pizza, Veggie Supreme]
```

### MCP Message Format (JSON-RPC)

```json
// Request
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "get_products_by_category",
    "arguments": {"category": "pizza"}
  }
}

// Response
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "content": [{"type": "text", "text": "[{\"name\": \"Margherita Pizza\"...}]"}]
  }
}
```

### stdio vs SSE

**stdio (Standard Input/Output)**
```
┌──────────────┐  stdin   ┌──────────────┐
│   AI Client  │─────────►│  MCP Server  │
│  (Windsurf)  │◄─────────│  (Python)    │
└──────────────┘  stdout  └──────────────┘

- Server runs as subprocess
- Communication via command line
- Local only
```

**SSE (Server-Sent Events)**
```
┌──────────────┐   HTTP   ┌──────────────┐
│   AI Client  │─────────►│  MCP Server  │
│  (ChatGPT)   │◄─────────│  (FastAPI)   │
└──────────────┘   SSE    └──────────────┘

- Server runs independently
- Communication via HTTP
- Can be remote (with ngrok, etc.)
```

---

## Building Your Own AI App

If you have your own LLM (like Databricks), you don't need MCP at all. You control everything.

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        YOUR SYSTEM                              │
└─────────────────────────────────────────────────────────────────┘

┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Frontend   │────►│   Backend   │────►│  Databricks │
│  (React/    │     │  (FastAPI)  │     │    LLM      │
│   HTML)     │◄────│             │◄────│             │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Tools     │
                    │ (Functions) │
                    └─────────────┘
```

### The Code Pattern

```python
# 1. Define your tools
@tool
def search_products(query: str) -> str:
    """Search for food products by keyword"""
    results = [p for p in PRODUCTS if query.lower() in p["name"].lower()]
    return json.dumps(results)

# 2. Bind tools to your LLM
model = ChatDatabricks(endpoint="databricks-claude-3-7-sonnet")
model_with_tools = model.bind_tools([search_products])

# 3. Call the model
response = model_with_tools.invoke([HumanMessage(content="Find pizza")])

# 4. Execute tool if requested
if response.tool_calls:
    tool_name = response.tool_calls[0]["name"]
    tool_args = response.tool_calls[0]["args"]
    result = search_products.invoke(tool_args)
```

---

## Comparison

| Feature | MCP | OpenAPI/Swagger | Custom LLM App |
|---------|-----|-----------------|----------------|
| **Purpose** | AI-to-tools standard | API documentation | Full control |
| **Works with** | Claude, Windsurf, ChatGPT | ChatGPT Actions | Any LLM |
| **Protocol** | JSON-RPC | REST HTTP | Your choice |
| **Hosting** | Local or remote | Must be public | Your choice |
| **Complexity** | Medium | Medium | Higher |
| **Flexibility** | Limited to protocol | Limited to REST | Unlimited |

### MCP vs OpenAPI

```
MCP:
  - Designed for AI
  - Tool-centric (name, description, schema)
  - JSON-RPC protocol
  - Supports stdio (local)

OpenAPI:
  - Designed for web APIs
  - Endpoint-centric (paths, methods)
  - REST protocol
  - HTTP only
```

---

## When to Use What

### Decision Tree

```
Do you want to plug into existing AI platforms?
├── Yes → Do you need ChatGPT Custom GPTs?
│         ├── Yes → Use OpenAPI (ChatGPT Actions)
│         └── No → Use MCP
└── No → Building your own app?
         ├── Yes → Use LangChain tools + your LLM
         └── No → Just build a REST API
```

### Quick Guide

| I want to... | Use this |
|--------------|----------|
| Add tools to Claude Desktop | MCP (stdio) |
| Add tools to Windsurf | MCP (stdio) |
| Add tools to ChatGPT | MCP (SSE) or OpenAPI |
| Build my own AI assistant | LangChain + your LLM |
| Build a public API | OpenAPI/REST |

---

## Hands-On Examples

### Example 1: MCP Server (stdio)

```python
# mcp-server-stdio/server.py
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

server = Server("food-products")

@server.list_tools()
async def list_tools():
    return [Tool(
        name="get_menu",
        description="Get the full menu",
        inputSchema={"type": "object", "properties": {}}
    )]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "get_menu":
        return [TextContent(type="text", text=json.dumps(MENU))]

# Run with: npx @modelcontextprotocol/inspector python server.py
```

### Example 2: MCP Server (SSE)

```python
# mcp-server-sse/server.py
from fastapi import FastAPI
from sse_starlette.sse import EventSourceResponse

app = FastAPI()

@app.post("/sse")
async def handle_mcp(request: Request):
    body = await request.json()
    method = body.get("method")
    
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": body["id"], "result": {"tools": TOOLS}}
    elif method == "tools/call":
        result = execute_tool(body["params"]["name"], body["params"]["arguments"])
        return {"jsonrpc": "2.0", "id": body["id"], "result": {"content": [{"type": "text", "text": result}]}}

# Run with: python server.py
# Connect via: http://localhost:8001/sse
```

### Example 3: ChatGPT Plugin (OpenAPI)

```python
# chatgpt-actions/main.py
from fastapi import FastAPI

app = FastAPI(title="Food Products API")

@app.get("/category/{category}", summary="Get products by category")
def get_by_category(category: str):
    """Get all products in a specific category like pizza, burgers, salads."""
    return [p for p in PRODUCTS if p["category"] == category]

# FastAPI auto-generates /openapi.json
# Use ngrok to make it public, then add to ChatGPT
```

### Example 4: Custom LLM App (Databricks)

```python
# custom-llm-app/app.py
from langchain_databricks import ChatDatabricks
from langchain_core.tools import tool

chat_model = ChatDatabricks(endpoint="databricks-claude-3-7-sonnet")

@tool
def get_products_by_category(category: str) -> str:
    """Get products in a category: pizza, burgers, salads, sides, drinks, desserts"""
    results = [p for p in PRODUCTS if p["category"] == category]
    return json.dumps(results)

model_with_tools = chat_model.bind_tools([get_products_by_category])
response = model_with_tools.invoke([HumanMessage(content="Show me pizzas")])
```

---

## Glossary

| Term | Definition |
|------|------------|
| **MCP** | Model Context Protocol - standard for AI-to-tool communication |
| **OpenAPI/Swagger** | Standard for describing REST APIs |
| **A2A** | Agent-to-Agent protocol for AI agents communicating |
| **Function Calling** | LLM's ability to output structured tool calls |
| **Tool** | A function the AI can call (search, get data, etc.) |
| **stdio** | Standard input/output - command-line communication |
| **SSE** | Server-Sent Events - HTTP streaming protocol |
| **JSON-RPC** | Protocol for remote procedure calls using JSON |
| **ngrok** | Tool to expose local servers to the internet |
| **LangChain** | Framework for building LLM applications |

---

## Quick Reference Commands

```bash
# MCP Inspector (stdio)
npx @modelcontextprotocol/inspector python server.py

# MCP Inspector (SSE)
python server.py  # Start server first
npx @modelcontextprotocol/inspector  # Then connect to http://localhost:8001/sse

# Expose local server to internet
ngrok http 8000

# Run custom LLM app
cd custom-llm-app && python app.py
# Open http://localhost:8002
```

---

*Created as a learning primer for integrating custom applications with AI systems.*
