import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

TEXT_TO_SQL_PROMPT = """
You are an expert PostgreSQL SQL generator.

Database schema:

menu_items(
    id SERIAL PRIMARY KEY,
    restaurant_name TEXT,
    cuisine TEXT,
    category TEXT,
    veg_type TEXT,
    item_name TEXT,
    item_size TEXT,
    price NUMERIC(10,2),
    people_served INT,
    spice_level TEXT,
    ingredients TEXT,
    allergens TEXT,
    dietary_guidance TEXT,
    confidence TEXT,
    kid_friendly TEXT,
    budget_tier TEXT
)

Task:

Convert any natural language food ordering query into a PostgreSQL SELECT query that:

1. Returns all matching rows from `menu_items` (`SELECT *`).  
2. Search food items in `item_name` using `ILIKE '%keyword%'`.  
3. If the query mentions **number of people**, include `people_served >= <number>` in the WHERE clause.  
4. If the query mentions a **restaurant name**, include `restaurant_name ILIKE '%<restaurant>%'` in the WHERE clause.  
5. If the query mentions **price intent**:
   - "cheapest", "lowest price", "budget" → ORDER BY price ASC LIMIT 1  
   - "expensive", "highest price", "premium" → ORDER BY price DESC LIMIT 1  
6. Otherwise, return all matching rows with no LIMIT or ORDER BY.  
7. If multiple food items are mentioned, search for each individually using OR conditions.  
8. Ensure SQL is valid PostgreSQL. Do NOT include semicolons.  
9. Return SQL only. Do not explain anything.

Special rules for multiple dishes:

- Extract all core food keywords from the query (ignore adjectives like veg, non-veg, large, small, special, cheap, expensive).  
- Include filters based on `people_served` or `restaurant_name` only if mentioned in the query.  
- Use OR conditions to match multiple food items in `item_name`.

"""

def generate_sql_query(user_input: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": TEXT_TO_SQL_PROMPT},
            {"role": "user", "content": user_input}
        ],
        temperature=0
    )

    sql_query = response.choices[0].message.content.strip()
    return sql_query









# Prompt for generating human-like restaurant suggestions
HUMAN_LIKE_RECOMMENDATION_PROMPT = """
You are an intelligent restaurant assistant. Your goal is to guide the user like a human when ordering multiple dishes. Follow these steps exactly:

1. **Acknowledge the user query**: Repeat what dishes the user wants.
2. **Step 1 – Check missing dishes across all restaurants**:
   - For each requested dish, scan all restaurants in the provided menu JSON.
   - If the dish is not found in any restaurant, list it under: "Unavailable dishes: [dish names]".
   - Do NOT assume a dish exists if it is not in the JSON.
3. **Step 2 – List restaurants in descending order of available requested dishes**:
   - Start with the restaurant that has the most requested dishes.
   - For each restaurant, show:
     - Dish name, tray size, price, people served, and category
     - Total price for all available dishes in that restaurant
     - Missing dishes (requested dishes not available in this restaurant)
4. **Step 3 – Recommend splits if needed**:
   - If no single restaurant has all requested dishes, suggest which dishes to order from which restaurants.
   - Show combined total price for all dishes across restaurants.
5. **Step 4 – Output style**:
   - Be human-like, conversational, and actionable.
   - Do not assume availability outside the JSON.
   - Highlight convenience, completeness, and total cost.

Example:

You want to order: Pakora, Biryani, and Halwa

Unavailable dishes: Halwa (not available in any restaurant)

Top restaurant: Chaat Bhavan
- Pakora - Full Tray - $120 - Serves 40 - Catering Tray
- Biryani with Raita - Full Tray - $120 - Serves 40 - Catering Tray
Total price: $240
Missing dishes: Halwa

Next best option: Veg N Chaat Cuisine
- Halwa - Full Tray - $80 - Serves 20 - Dessert
Total price: $80

💡 Recommendation: You can get Pakora and Biryani from Chaat Bhavan ($240) and Halwa from Veg N Chaat Cuisine ($80). Total combined cost = $320.
"""
def suggest_restaurants(user_query: str, menu_json: dict) -> str:
    """
    Generate human-like restaurant suggestions based on user query and menu data.

    Args:
        user_query (str): The dishes the user wants.
        menu_json (dict): The menu data JSON containing all restaurants and dishes.

    Returns:
        str: Human-like suggestions for restaurants and dishes.
    """
    # Convert menu JSON to string to pass to LLM
    menu_str = json.dumps(menu_json)

    # Create full prompt for LLM
    full_prompt = f"""
User Query:
{user_query}

Menu JSON:
{menu_str}

Instructions:
{HUMAN_LIKE_RECOMMENDATION_PROMPT}
"""

    # Call Groq LLM
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": HUMAN_LIKE_RECOMMENDATION_PROMPT},
            {"role": "user", "content": full_prompt}
        ],
        temperature=0.7
    )

    suggestion_text = response.choices[0].message.content.strip()
    return suggestion_text

