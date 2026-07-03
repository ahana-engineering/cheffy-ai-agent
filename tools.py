import os
import requests
from dotenv import load_dotenv

load_dotenv()


def search_recipes_web(query: str) -> str:
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return ""

    try:
        url = "https://api.tavily.com/search"
        payload = {
            "api_key": api_key,
            "query": f"recipe {query}",
            "search_depth": "basic",
            "max_results": 3,
            "include_answer": True,
        }
        response = requests.post(url, json=payload, timeout=10)
        data = response.json()

        results = []
        if data.get("answer"):
            results.append(data["answer"])
        for r in data.get("results", [])[:2]:
            results.append(f"- {r['title']}: {r['content'][:200]}...")
        return "\n".join(results) if results else ""

    except Exception:
        return ""


def get_nutrition_info(ingredient: str) -> str:
    try:
        url = "https://world.openfoodfacts.org/cgi/search.pl"
        params = {
            "search_terms": ingredient,
            "search_simple": 1,
            "action": "process",
            "json": 1,
            "page_size": 1,
        }
        response = requests.get(url, params=params, timeout=10)

        if response.status_code != 200 or not response.text.strip():
            return f"No nutrition data found for '{ingredient}'."

        data = response.json()
        products = data.get("products", [])
        if not products:
            return f"No nutrition data found for '{ingredient}'."

        product = products[0]
        nutriments = product.get("nutriments", {})
        name = product.get("product_name", ingredient) or ingredient

        fields = [
            ("energy-kcal_100g", "Calories", "kcal"),
            ("proteins_100g", "Protein", "g"),
            ("carbohydrates_100g", "Carbs", "g"),
            ("fat_100g", "Fat", "g"),
            ("fiber_100g", "Fiber", "g"),
        ]

        lines = [f"**{name}** (per 100g):"]
        found_any = False
        for key, label, unit in fields:
            val = nutriments.get(key)
            if val is not None:
                lines.append(f"- {label}: {round(val, 1)}{unit}")
                found_any = True

        if not found_any:
            return f"No detailed nutrition data available for '{ingredient}'."

        return "\n".join(lines)

    except Exception:
        return f"Could not retrieve nutrition data for '{ingredient}' right now."


def check_dietary_compatibility(ingredients: list, diet: str) -> str:
    diet = diet.lower().strip()

    avoid = {
        "vegan": ["meat", "chicken", "beef", "pork", "fish", "shrimp", "egg",
                  "milk", "cheese", "butter", "cream", "honey", "gelatin", "bacon", "lamb"],
        "vegetarian": ["meat", "chicken", "beef", "pork", "fish", "shrimp", "gelatin", "bacon", "lamb"],
        "keto": ["rice", "pasta", "bread", "sugar", "potato", "corn", "oats",
                 "flour", "sweet potato", "banana", "apple", "orange", "quinoa", "beans", "lentils"],
        "gluten-free": ["wheat", "flour", "bread", "pasta", "barley", "rye",
                        "soy sauce", "beer", "couscous", "semolina"],
        "dairy-free": ["milk", "cheese", "butter", "cream", "yogurt", "ghee",
                       "whey", "casein", "lactose"],
        "nut-free": ["almond", "peanut", "walnut", "cashew", "pecan", "pistachio",
                     "hazelnut", "macadamia", "nut"],
    }

    if diet not in avoid:
        return f"Diet type '{diet}' not recognised. Supported: vegan, vegetarian, keto, gluten-free, dairy-free, nut-free."

    avoid_list = avoid[diet]
    conflicts = []
    for ingredient in ingredients:
        ing_lower = ingredient.lower()
        for avoid_item in avoid_list:
            if avoid_item in ing_lower:
                conflicts.append(f"'{ingredient}' ({avoid_item})")
                break

    if conflicts:
        return f"Not fully {diet}-compatible. Issues: {', '.join(conflicts)}"
    return f"All ingredients are {diet}-compatible."


if __name__ == "__main__":
    print("Testing tools...\n")
    print("--- Nutrition ---")
    print(get_nutrition_info("chicken breast"))
    print("\n--- Diet check ---")
    print(check_dietary_compatibility(["tofu", "spinach", "olive oil"], "vegan"))
    print(check_dietary_compatibility(["chicken", "rice"], "vegan"))
