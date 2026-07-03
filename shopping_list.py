"""
Shopping list generator — extracts ingredients from recipe/menu text
and organizes them by grocery category for an easy-to-shop PDF.
"""
import re

CATEGORY_KEYWORDS = {
    "Produce": [
        "onion", "garlic", "tomato", "potato", "carrot", "spinach", "lettuce",
        "pepper", "cucumber", "lemon", "lime", "ginger", "cilantro", "coriander",
        "parsley", "basil", "mint", "broccoli", "cauliflower", "cabbage",
        "mushroom", "zucchini", "eggplant", "avocado", "banana", "apple",
        "berries", "beans", "peas", "corn", "celery", "scallion", "green onion",
        "chili", "chilli", "jalapeno", "kale", "sweet potato",
    ],
    "Meat & Seafood": [
        "chicken", "beef", "pork", "fish", "shrimp", "salmon", "turkey",
        "bacon", "sausage", "lamb", "mutton", "prawns", "crab", "tuna",
    ],
    "Dairy & Eggs": [
        "milk", "cheese", "butter", "cream", "yogurt", "yoghurt", "egg",
        "ghee", "paneer", "mozzarella", "parmesan", "sour cream",
    ],
    "Grains & Bread": [
        "rice", "pasta", "bread", "flour", "noodles", "quinoa", "oats",
        "tortilla", "couscous", "vermicelli", "naan", "roti",
    ],
    "Pantry & Spices": [
        "salt", "sugar", "oil", "vinegar", "soy sauce", "cumin", "turmeric",
        "paprika", "cinnamon", "cardamom", "pepper", "spice", "sauce",
        "honey", "stock", "broth", "baking powder", "baking soda", "yeast",
        "vanilla", "cornstarch", "tamarind", "mustard seed", "chili powder",
        "garam masala", "curry powder", "sesame oil", "coconut milk",
    ],
    "Legumes & Nuts": [
        "lentil", "chickpea", "black bean", "kidney bean", "almond",
        "cashew", "peanut", "walnut", "tofu", "dal", "lentils",
    ],
}


def categorize(ingredient: str) -> str:
    lo = ingredient.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in lo:
                return category
    return "Other"


def extract_ingredients(content: str) -> list:
    """Pull out all bullet-point ingredient lines from recipe/menu text."""
    ingredients = []
    lines = content.split('\n')
    in_ingredients_section = False

    for line in lines:
        raw = line.strip()
        if not raw:
            continue

        lo = raw.lower()

        # Detect ingredients section start
        if re.match(r'^\*\*\s*ingredients', raw, re.I) or lo.startswith('ingredients:') or lo == '## ingredients':
            in_ingredients_section = True
            continue

        # Detect when we leave the ingredients section (next header/section)
        if in_ingredients_section and (
            raw.startswith('##') or
            re.match(r'^\*\*\s*(steps|instructions|directions|method|tips|nutrition|dietary)', raw, re.I)
        ):
            in_ingredients_section = False
            continue

        # Collect bullets while in an ingredients section
        if in_ingredients_section and (raw.startswith('- ') or raw.startswith('* ')):
            item = raw[2:].strip()
            item = re.sub(r'\*\*(.*?)\*\*', r'\1', item)
            item = re.sub(r'\*(.*?)\*', r'\1', item)
            if item:
                ingredients.append(item)

    return ingredients


def merge_duplicates(ingredients: list) -> list:
    """Simple dedup — merges exact and near-exact matches, keeps first occurrence."""
    seen = {}
    for item in ingredients:
        # Normalize for matching: strip quantities/units roughly
        key = re.sub(r'^[\d/.\s]+(cups?|tbsp|tsp|g|kg|ml|l|oz|lb|cloves?|pieces?|cans?)?\s*', '', item.lower()).strip()
        key = re.sub(r'\s+', ' ', key)
        if key not in seen:
            seen[key] = item
    return list(seen.values())


def build_shopping_list(content: str) -> dict:
    """
    Extract ingredients from recipe/menu content and organize by category.
    Returns: {category: [items]}
    """
    raw_ingredients = extract_ingredients(content)
    deduped = merge_duplicates(raw_ingredients)

    categorized = {}
    for item in deduped:
        cat = categorize(item)
        categorized.setdefault(cat, []).append(item)

    # Sort categories in a sensible shopping order
    order = ["Produce", "Meat & Seafood", "Dairy & Eggs", "Grains & Bread",
             "Legumes & Nuts", "Pantry & Spices", "Other"]
    ordered = {cat: categorized[cat] for cat in order if cat in categorized}
    return ordered


SHOPPING_TRIGGERS = [
    "shopping list", "grocery list", "groceries", "what do i need to buy",
    "ingredients list", "shopping for", "buy for this", "generate a list",
]


def is_shopping_list_request(text: str) -> bool:
    lo = text.lower()
    return any(t in lo for t in SHOPPING_TRIGGERS)
