# MCP Server (SSE transport)

MCP server using SSE (Server-Sent Events) transport for web-based AI clients.

## Works With

- ChatGPT MCP Apps
- Web clients
- MCP Inspector (SSE mode)

## Usage

### Start the Server

```bash
python server.py
# Server runs on http://localhost:8001
```

### Test with MCP Inspector

1. Start the server: `python server.py`
2. Run: `npx @modelcontextprotocol/inspector`
3. Select **SSE** transport
4. Enter URL: `http://localhost:8001/sse`

### Make Public (for ChatGPT)

```bash
ngrok http 8001
# Use the https URL in ChatGPT MCP Apps
```

## Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/sse` | GET | SSE connection |
| `/sse` | POST | MCP message handler |

## Available Tools

| Tool | Description |
|------|-------------|
| `search_products` | Search products by keyword |
| `get_products_by_category` | Get products in a category |
| `get_menu` | Get the full menu |
