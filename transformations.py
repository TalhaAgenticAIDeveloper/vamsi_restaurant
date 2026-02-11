from collections import defaultdict
from decimal import Decimal

def parse_restaurant_results(results_list):
    """
    Takes a list of SQL result dictionaries (already fetched from DB)
    and returns a dictionary where each restaurant is a key and its dishes
    are listed as dicts.
    
    Args:
        results_list (list): List of dictionaries, each representing a row.
        
    Returns:
        dict: {restaurant_name: [dish_info_dict, ...], ...}
    """
    restaurants = defaultdict(list)
    
    for row in results_list:
        restaurant = row.get("restaurant_name")
        if not restaurant:
            continue  # skip rows without restaurant name

        # Convert price to float if needed
        price = row.get("price")
        if price is not None:
            if isinstance(price, Decimal):
                price = float(price)
            elif isinstance(price, str):
                try:
                    # convert string like "Decimal('120.00')" to float
                    price = float(price.strip("Decimal()'\""))
                except:
                    price = None

        # Build dish info
        dish_info = {
            "id": row.get("id"),
            "item_name": row.get("item_name"),
            "item_size": row.get("item_size"),
            "price": price,
            "people_served": row.get("people_served"),
            "spice_level": row.get("spice_level"),
            "ingredients": row.get("ingredients"),
            "allergens": row.get("allergens"),
            "dietary_guidance": row.get("dietary_guidance"),
            "confidence": row.get("confidence"),
            "kid_friendly": row.get("kid_friendly"),
            "veg_type": row.get("veg_type"),
            "category": row.get("category"),
            "budget_tier": row.get("budget_tier")
        }

        restaurants[restaurant].append(dish_info)

    return dict(restaurants)