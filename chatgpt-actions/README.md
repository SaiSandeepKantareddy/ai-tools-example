# ChatGPT Actions (REST API)

REST API with OpenAPI specification for ChatGPT Custom GPTs.

## Works With

- ChatGPT Custom GPTs (Actions)
- Any REST client
- Swagger UI

## Usage

### Start the Server

```bash
python main.py
# Server runs on http://localhost:8000
```

### View API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Connect to ChatGPT

1. Start server: `python main.py`
2. Make public: `ngrok http 8000`
3. In ChatGPT:
   - Create Custom GPT
   - Add Action
   - Import from URL: `https://your-ngrok-url/openapi.json`

## Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/search?query=pizza` | GET | Search products |
| `/category/{category}` | GET | Get products by category |
| `/menu` | GET | Get full menu |
| `/product/{id}` | GET | Get product details |
| `/categories` | GET | List all categories |

## Example Requests

```bash
# Search
curl http://localhost:8000/search?query=pizza

# Get category
curl http://localhost:8000/category/pizza

# Get menu
curl http://localhost:8000/menu
```
