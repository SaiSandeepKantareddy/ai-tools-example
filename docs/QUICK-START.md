# Quick Start Guide

Get up and running in 5 minutes.

## Prerequisites

```bash
# Check Python version (3.9+ required)
python --version

# Check Node.js (for MCP Inspector)
node --version
```

## Installation

```bash
# Clone the repo
git clone https://github.com/your-username/ai-tools-example.git
cd ai-tools-example

# Install dependencies
pip install -r requirements.txt
```

## Run Examples

### 1. MCP Server (stdio) - Test with Inspector

```bash
npx @modelcontextprotocol/inspector python mcp-server-stdio/server.py
```

Open the URL shown in terminal. Select **stdio** transport.

### 2. MCP Server (SSE) - Web-based

```bash
# Terminal 1: Start server
python mcp-server-sse/server.py

# Terminal 2: Open Inspector
npx @modelcontextprotocol/inspector
# Select SSE → Enter: http://localhost:8001/sse
```

### 3. ChatGPT Actions - REST API

```bash
python chatgpt-actions/main.py
# Open http://localhost:8000/docs for Swagger UI
```

### 4. Custom LLM App

```bash
# Copy and edit environment file
cp .env.example .env
# Edit .env with your Databricks or OpenAI credentials

# Run the app
python custom-llm-app/app.py
# Open http://localhost:8002
```

## Test Queries

Try these in any of the examples:

- "What pizzas do you have?"
- "Show me the full menu"
- "Any vegetarian options?"
- "What burgers are available?"

## Next Steps

- Read the full [AI-TOOLS-PRIMER.md](./AI-TOOLS-PRIMER.md)
- Configure for Claude Desktop or Windsurf
- Deploy to production with ngrok or cloud hosting
