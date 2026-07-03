import json
import os

MEMORY_FILE = "memory.json"


def load_memory() -> dict:
    """Load user preferences from file."""
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "dietary_preferences": [],
        "liked_recipes": [],
        "disliked_ingredients": [],
        "cooking_skill": "beginner",
    }


def save_memory(memory: dict):
    """Save user preferences to file."""
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)


def update_preference(memory: dict, key: str, value) -> dict:
    """Update a specific preference and save."""
    memory[key] = value
    save_memory(memory)
    return memory


def add_liked_recipe(memory: dict, recipe_name: str) -> dict:
    """Add a recipe to liked list."""
    if recipe_name not in memory["liked_recipes"]:
        memory["liked_recipes"].append(recipe_name)
        save_memory(memory)
    return memory


def memory_to_context(memory: dict) -> str:
    """Convert memory into a context string for the agent."""
    parts = []
    if memory.get("dietary_preferences"):
        parts.append(f"Dietary preferences: {', '.join(memory['dietary_preferences'])}")
    if memory.get("disliked_ingredients"):
        parts.append(f"Avoid ingredients: {', '.join(memory['disliked_ingredients'])}")
    if memory.get("liked_recipes"):
        parts.append(f"Previously liked: {', '.join(memory['liked_recipes'][-5:])}")
    if memory.get("cooking_skill"):
        parts.append(f"Cooking skill level: {memory['cooking_skill']}")
    return "\n".join(parts) if parts else "No preferences saved yet."
