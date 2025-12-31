# Custom LLM App

Build your own AI assistant with your own LLM and tools.

## Works With

- Databricks (Claude, DBRX, Llama, etc.)
- OpenAI
- Any LangChain-compatible LLM

## Setup

### 1. Configure Environment

Copy `.env.example` to `.env` in the project root:

```bash
cp ../.env.example ../.env
```

Edit `.env` with your credentials:

```bash
# For Databricks
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your-token-here
DATABRICKS_ENDPOINT=databricks-claude-3-7-sonnet

# OR for OpenAI
OPENAI_API_KEY=your-openai-key-here
```

### 2. Run the App

```bash
python app.py
# Open http://localhost:8002
```

## Features

- **Web UI**: Simple chat interface
- **Tool Calling**: LLM decides which tool to call
- **Mock Mode**: Works without LLM for demo purposes

## How It Works

```
User: "Show me pizzas"
         │
         ▼
┌─────────────────────────────┐
│  LLM reads tool descriptions│
│  Decides: call              │
│  get_products_by_category   │
│  with category="pizza"      │
└─────────────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  Tool executes              │
│  Returns pizza products     │
└─────────────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│  UI displays results        │
└─────────────────────────────┘
```

## Available Tools

| Tool | Description |
|------|-------------|
| `search_products` | Search products by keyword |
| `get_products_by_category` | Get products in a category |
| `get_menu` | Get the full menu |
