import importlib
import json

try:
    ollama = importlib.import_module("ollama")
    HAS_OLLAMA = True
except ImportError:
    ollama = None
    HAS_OLLAMA = False


def _get_smart_fallback(name: str, category: str, user_desc: str = None, user_price=None) -> dict:
    """Fallback generator when Ollama is unavailable."""
    name_str = name or "Item"
    cat_str = category or "General"
    
    clean_desc = user_desc.strip() if (user_desc and str(user_desc).strip()) else None

    if "book" in cat_str.lower() or "novel" in name_str.lower():
        fallback_desc = f"'{name_str}' is a compelling book in the {cat_str} category, perfect for readers looking for an engaging narrative."
        default_price = 299.0
    elif "cloth" in cat_str.lower() or "apparel" in cat_str.lower():
        fallback_desc = f"High-quality {name_str} crafted with comfortable fabric and durable stitching for everyday wear."
        default_price = 799.0
    elif "tech" in cat_str.lower() or "electron" in cat_str.lower():
        fallback_desc = f"Reliable {name_str} featuring modern specifications and sleek design for performance and convenience."
        default_price = 14999.0
    else:
        fallback_desc = f"Quality {name_str} in the {cat_str} category, built for everyday use and value."
        default_price = 499.0

    user_price_float = None
    if user_price is not None:
        try:
            user_price_float = float(user_price)
        except (ValueError, TypeError):
            user_price_float = None

    final_price = user_price_float if (user_price_float and user_price_float > 0) else default_price

    return {
        "description": clean_desc or fallback_desc,
        "price": round(final_price, 2)
    }


def enrich_product_details(name: str, category: str, user_desc: str = None, user_price=None) -> dict:
    """
    Enriches product details using local Ollama AI.
    """
    user_desc = user_desc.strip() if (user_desc and str(user_desc).strip()) else None

    # Verify library availability
    if not HAS_OLLAMA or ollama is None:
        print("⚠️ [OLLAMA SERVICE] 'ollama' package not detected in current Python environment. Using fallback.")
        return _get_smart_fallback(name, category, user_desc, user_price)

    prompt = f"""
    You are an e-commerce product catalog manager for the Indian market.

    Product Details:
    - Name: {name}
    - Category: {category}

    Task:
    1. Description: Write an engaging 50 to 70-word product description specifically for "{name}". Detail key features, usability, and benefits.
    2. Price: Predict a realistic Indian market retail price in Indian Rupees (INR ₹) as a plain number.

    Respond ONLY with valid JSON matching this exact structure:
    {{"description": "...", "price": 499.00}}
    """

    try:
        response = ollama.chat(
            model='llama3.2',
            messages=[{'role': 'user', 'content': prompt}],
            format='json',
            options={'temperature': 0.3}
        )

        data = json.loads(response['message']['content'])

        ai_desc = data.get("description")
        final_desc = user_desc if user_desc else ai_desc

        predicted_price = float(data.get("price", 499.0))

        user_price_float = None
        if user_price is not None:
            try:
                user_price_float = float(user_price)
            except (ValueError, TypeError):
                user_price_float = None

        final_price = user_price_float if (user_price_float and user_price_float > 0) else predicted_price

        return {
            "description": final_desc,
            "price": round(final_price, 2)
        }

    except Exception as err:
        print(f"\n❌ [OLLAMA EXCEPTION]: {err}\n")
        return _get_smart_fallback(name, category, user_desc, user_price)