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

### Hosted API Key Example

Use `xquik-openapi.json` when you want a read-only hosted API example instead
of the local food-products API. It demonstrates:

- header API key authentication with `x-api-key`
- imported OpenAPI actions that call a public HTTPS API
- read-only social search, user search, and post lookup operations

In ChatGPT, upload `xquik-openapi.json` as the action schema and set the API key
in the action authentication settings.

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
