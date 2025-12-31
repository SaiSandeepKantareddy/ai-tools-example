#!/usr/bin/env python3
"""
Custom LLM App with Tool Calling.
Uses your own LLM (Databricks, OpenAI, etc.) with LangChain tools.

Run with:
    python app.py
    # Server runs on http://localhost:8002
"""

import os
import sys
import json

# Add parent directory to path for shared imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from shared.products import PRODUCTS, CATEGORIES

# Load environment variables from .env file
load_dotenv()

app = FastAPI(title="Custom LLM + Tools App")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_llm():
    """
    Get the LLM instance based on environment configuration.
    Supports Databricks or falls back to a mock for demo.
    """
    databricks_host = os.getenv("DATABRICKS_HOST")
    databricks_token = os.getenv("DATABRICKS_TOKEN")
    databricks_endpoint = os.getenv("DATABRICKS_ENDPOINT", "databricks-claude-3-7-sonnet")
    
    if databricks_host and databricks_token:
        from langchain_databricks import ChatDatabricks
        return ChatDatabricks(endpoint=databricks_endpoint, temperature=0.0)
    
    # Fallback: Check for OpenAI
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model="gpt-4o-mini", temperature=0.0)
    
    # No LLM configured - return None (will use mock)
    return None


def call_llm_with_tools(user_message: str):
    """
    Call LLM with tool binding.
    Returns the response and tools list.
    """
    from langchain_core.messages import HumanMessage
    from langchain_core.tools import tool
    
    @tool
    def search_products(query: str) -> str:
        """Search for food products by name or keyword like 'pizza' or 'veggie'"""
        query_lower = query.lower()
        results = [p for p in PRODUCTS.values() 
                   if query_lower in p["name"].lower() or query_lower in p["description"].lower()]
        return json.dumps({"results": results, "count": len(results)})
    
    @tool
    def get_products_by_category(category: str) -> str:
        """Get all products in a category. Categories: pizza, burgers, salads, sides, drinks, desserts"""
        results = [p for p in PRODUCTS.values() if p["category"] == category.lower()]
        return json.dumps({"products": results, "count": len(results)})
    
    @tool
    def get_menu() -> str:
        """Get the full menu with all products organized by category"""
        menu = {cat: [p for p in PRODUCTS.values() if p["category"] == cat] for cat in CATEGORIES}
        return json.dumps({"menu": menu})
    
    tools = [search_products, get_products_by_category, get_menu]
    
    llm = get_llm()
    
    if llm:
        # Real LLM with tool binding
        model_with_tools = llm.bind_tools(tools)
        response = model_with_tools.invoke([HumanMessage(content=user_message)])
        return response, tools
    else:
        # Mock response for demo (no LLM configured)
        return mock_llm_response(user_message), tools


def mock_llm_response(user_message: str):
    """Mock LLM response for demo when no LLM is configured."""
    class MockResponse:
        def __init__(self, tool_calls=None, content=""):
            self.tool_calls = tool_calls or []
            self.content = content
    
    msg_lower = user_message.lower()
    
    if "pizza" in msg_lower:
        return MockResponse(tool_calls=[{"name": "get_products_by_category", "args": {"category": "pizza"}}])
    elif "burger" in msg_lower:
        return MockResponse(tool_calls=[{"name": "get_products_by_category", "args": {"category": "burgers"}}])
    elif "menu" in msg_lower:
        return MockResponse(tool_calls=[{"name": "get_menu", "args": {}}])
    elif "salad" in msg_lower:
        return MockResponse(tool_calls=[{"name": "get_products_by_category", "args": {"category": "salads"}}])
    else:
        # Default to search
        words = msg_lower.split()
        query = words[-1] if words else "food"
        return MockResponse(tool_calls=[{"name": "search_products", "args": {"query": query}}])


class ChatRequest(BaseModel):
    message: str


@app.post("/chat")
async def chat(request: ChatRequest):
    """Main chat endpoint."""
    user_message = request.message
    print(f"\n{'='*50}")
    print(f"📥 User: {user_message}")
    
    response, tools = call_llm_with_tools(user_message)
    
    print(f"🤖 LLM Response: {response}")
    
    if response.tool_calls:
        tool_call = response.tool_calls[0]
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        
        print(f"🔧 Tool call: {tool_name}({tool_args})")
        
        # Execute the tool
        for t in tools:
            if t.name == tool_name:
                tool_result = t.invoke(tool_args)
                break
        else:
            tool_result = json.dumps({"error": f"Tool {tool_name} not found"})
        
        print(f"✅ Tool result: {tool_result[:200]}...")
        
        return {
            "response": "Here's what I found:",
            "tool_called": tool_name,
            "tool_args": tool_args,
            "raw_result": json.loads(tool_result)
        }
    
    return {"response": response.content}


@app.get("/", response_class=HTMLResponse)
async def frontend():
    """Simple chat UI."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Food Assistant</title>
        <style>
            * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
            body { max-width: 800px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
            h1 { color: #333; }
            #chat { background: white; border-radius: 12px; padding: 20px; min-height: 400px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .message { margin: 10px 0; padding: 12px 16px; border-radius: 12px; max-width: 80%; }
            .user { background: #007bff; color: white; margin-left: auto; text-align: right; }
            .assistant { background: #e9ecef; color: #333; }
            .tool-info { font-size: 12px; color: #666; margin-top: 5px; }
            #input-area { display: flex; gap: 10px; }
            #message { flex: 1; padding: 12px 16px; border: 2px solid #ddd; border-radius: 25px; font-size: 16px; }
            #message:focus { outline: none; border-color: #007bff; }
            button { padding: 12px 24px; background: #007bff; color: white; border: none; border-radius: 25px; cursor: pointer; font-size: 16px; }
            button:hover { background: #0056b3; }
            .examples { margin-top: 20px; }
            .examples button { background: #6c757d; margin: 5px; padding: 8px 16px; font-size: 14px; }
        </style>
    </head>
    <body>
        <h1>🍕 Food Assistant</h1>
        <p>Ask me about our menu! Powered by your own LLM + Tools.</p>
        
        <div id="chat"></div>
        
        <div id="input-area">
            <input type="text" id="message" placeholder="Ask about our food..." onkeypress="if(event.key==='Enter')sendMessage()">
            <button onclick="sendMessage()">Send</button>
        </div>
        
        <div class="examples">
            <p>Try these:</p>
            <button onclick="ask('What pizzas do you have?')">🍕 Pizzas</button>
            <button onclick="ask('Show me the full menu')">📋 Full Menu</button>
            <button onclick="ask('Any vegetarian options?')">🥗 Vegetarian</button>
            <button onclick="ask('What burgers are available?')">🍔 Burgers</button>
        </div>
        
        <script>
            const chat = document.getElementById('chat');
            
            function addMessage(text, isUser, toolInfo = null) {
                const div = document.createElement('div');
                div.className = 'message ' + (isUser ? 'user' : 'assistant');
                div.innerHTML = text;
                if (toolInfo) {
                    div.innerHTML += '<div class="tool-info">🔧 Called: ' + toolInfo + '</div>';
                }
                chat.appendChild(div);
                chat.scrollTop = chat.scrollHeight;
            }
            
            async function sendMessage() {
                const input = document.getElementById('message');
                const msg = input.value.trim();
                if (!msg) return;
                
                addMessage(msg, true);
                input.value = '';
                
                try {
                    const res = await fetch('/chat', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({message: msg})
                    });
                    const data = await res.json();
                    
                    let response = data.response;
                    if (data.raw_result) {
                        response = formatResult(data.raw_result);
                    }
                    
                    addMessage(response, false, data.tool_called ? data.tool_called + '(' + JSON.stringify(data.tool_args) + ')' : null);
                } catch (e) {
                    addMessage('Error: ' + e.message, false);
                }
            }
            
            function ask(q) {
                document.getElementById('message').value = q;
                sendMessage();
            }
            
            function formatResult(data) {
                if (data.products) {
                    return data.products.map(p => 
                        '<b>' + p.name + '</b> - $' + p.price + '<br><small>' + p.description + '</small>'
                    ).join('<br><br>');
                }
                if (data.menu) {
                    let html = '';
                    for (const [cat, items] of Object.entries(data.menu)) {
                        html += '<b>' + cat.toUpperCase() + '</b><br>';
                        html += items.map(p => '• ' + p.name + ' - $' + p.price).join('<br>');
                        html += '<br><br>';
                    }
                    return html;
                }
                if (data.results) {
                    return data.results.map(p => 
                        '<b>' + p.name + '</b> - $' + p.price + '<br><small>' + p.description + '</small>'
                    ).join('<br><br>');
                }
                return JSON.stringify(data, null, 2);
            }
        </script>
    </body>
    </html>
    """


if __name__ == "__main__":
    import uvicorn
    
    llm = get_llm()
    if llm:
        print("✅ LLM configured")
    else:
        print("⚠️  No LLM configured - using mock responses")
        print("   Set DATABRICKS_HOST/TOKEN or OPENAI_API_KEY in .env")
    
    print("\nStarting Custom LLM App on http://localhost:8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)
