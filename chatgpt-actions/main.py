#!/usr/bin/env python3
"""
REST API for ChatGPT Actions (Custom GPTs).
Uses OpenAPI/Swagger specification.

Run with:
    python main.py
    # Server runs on http://localhost:8000
    # OpenAPI spec at http://localhost:8000/openapi.json
    # Swagger UI at http://localhost:8000/docs
"""

import sys

# Add parent directory to path for shared imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from shared.products import PRODUCTS, CATEGORIES, search_products, get_by_category, get_menu, get_product

app = FastAPI(
    title="Food Products API",
    description="Search and browse food products for ordering. Use this API to find pizzas, burgers, salads, and more.",
    version="1.0.0",
    servers=[{"url": "http://localhost:8000", "description": "Local server"}]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://chat.openai.com", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/search", 
    summary="Search products",
    description="Search for food products by name or keyword. Use terms like 'pizza', 'veggie', 'cheese'.")
def api_search(query: str):
    """Search products by keyword."""
    results = search_products(query)
    return {"results": results, "count": len(results)}


@app.get("/category/{category}",
    summary="Get products by category",
    description="Get all products in a specific category. Available categories: pizza, burgers, salads, sides, drinks, desserts")
def api_category(category: str):
    """Get all products in a category."""
    if category.lower() not in CATEGORIES:
        return {"error": f"Invalid category. Available: {', '.join(CATEGORIES)}"}
    results = get_by_category(category)
    return {"category": category, "products": results, "count": len(results)}


@app.get("/menu",
    summary="Get full menu",
    description="Get the complete menu with all products organized by category")
def api_menu():
    """Get the full menu."""
    menu = get_menu()
    return {"menu": menu, "total_items": len(PRODUCTS)}


@app.get("/product/{product_id}",
    summary="Get product details",
    description="Get detailed information about a specific product by its ID")
def api_product(product_id: str):
    """Get a single product by ID."""
    product = get_product(product_id)
    if product:
        return product
    return {"error": "Product not found"}


@app.get("/categories",
    summary="List categories",
    description="Get a list of all available product categories")
def api_categories():
    """List all categories."""
    return {"categories": CATEGORIES}


@app.get("/")
def root():
    """Health check."""
    return {"status": "ok", "api": "food-products", "docs": "/docs"}


if __name__ == "__main__":
    print("Starting REST API on http://localhost:8000")
    print("OpenAPI spec: http://localhost:8000/openapi.json")
    print("Swagger UI: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
