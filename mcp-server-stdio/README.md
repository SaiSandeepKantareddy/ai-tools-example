# MCP Server (stdio transport)

MCP server using stdio transport for local AI clients.

## Works With

- Claude Desktop
- Windsurf
- MCP Inspector

## Usage

### Test with MCP Inspector

```bash
npx @modelcontextprotocol/inspector python server.py
```

### Configure for Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "food-products": {
      "command": "python",
      "args": ["/path/to/mcp-server-stdio/server.py"]
    }
  }
}
```

### Configure for Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "food-products": {
      "command": "python",
      "args": ["/path/to/mcp-server-stdio/server.py"]
    }
  }
}
```

## Available Tools

| Tool | Description |
|------|-------------|
| `search_products` | Search products by keyword |
| `get_products_by_category` | Get products in a category |
| `get_menu` | Get the full menu |
