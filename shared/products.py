"""
Shared product data used across all examples.
"""

PRODUCTS = {
    "1": {"id": "1", "name": "Margherita Pizza", "category": "pizza", "price": 12.99, "description": "Classic tomato, mozzarella, and basil"},
    "2": {"id": "2", "name": "Pepperoni Pizza", "category": "pizza", "price": 14.99, "description": "Loaded with pepperoni and cheese"},
    "3": {"id": "3", "name": "Veggie Supreme", "category": "pizza", "price": 15.99, "description": "Bell peppers, onions, mushrooms, olives"},
    "4": {"id": "4", "name": "Classic Burger", "category": "burgers", "price": 9.99, "description": "Beef patty, lettuce, tomato, pickles"},
    "5": {"id": "5", "name": "Cheese Burger", "category": "burgers", "price": 10.99, "description": "Classic burger with melted cheddar"},
    "6": {"id": "6", "name": "Veggie Burger", "category": "burgers", "price": 11.99, "description": "Plant-based patty with all the fixings"},
    "7": {"id": "7", "name": "Caesar Salad", "category": "salads", "price": 8.99, "description": "Romaine, parmesan, croutons, caesar dressing"},
    "8": {"id": "8", "name": "Greek Salad", "category": "salads", "price": 9.49, "description": "Cucumber, tomato, feta, olives, red onion"},
    "9": {"id": "9", "name": "Chicken Wings (8pc)", "category": "sides", "price": 11.99, "description": "Crispy wings with choice of sauce"},
    "10": {"id": "10", "name": "Garlic Bread", "category": "sides", "price": 4.99, "description": "Toasted bread with garlic butter"},
    "11": {"id": "11", "name": "Coca-Cola", "category": "drinks", "price": 2.49, "description": "Classic cola, 500ml"},
    "12": {"id": "12", "name": "Sprite", "category": "drinks", "price": 2.49, "description": "Lemon-lime soda, 500ml"},
    "13": {"id": "13", "name": "Water", "category": "drinks", "price": 1.99, "description": "Still water, 500ml"},
    "14": {"id": "14", "name": "Chocolate Brownie", "category": "desserts", "price": 5.99, "description": "Rich chocolate brownie with walnuts"},
    "15": {"id": "15", "name": "Cheesecake Slice", "category": "desserts", "price": 6.99, "description": "New York style cheesecake"},
}

CATEGORIES = ["pizza", "burgers", "salads", "sides", "drinks", "desserts"]


def search_products(query: str) -> list:
    """Search products by name or description."""
    query_lower = query.lower()
    return [p for p in PRODUCTS.values() 
            if query_lower in p["name"].lower() or query_lower in p["description"].lower()]


def get_by_category(category: str) -> list:
    """Get all products in a category."""
    return [p for p in PRODUCTS.values() if p["category"] == category.lower()]


def get_menu() -> dict:
    """Get full menu organized by category."""
    return {cat: [p for p in PRODUCTS.values() if p["category"] == cat] for cat in CATEGORIES}


def get_product(product_id: str) -> dict:
    """Get a single product by ID."""
    return PRODUCTS.get(product_id)
