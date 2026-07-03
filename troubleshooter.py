"""
Cooking troubleshooter — rule-based diagnosis + fixes for common cooking errors.
Used as a fallback when the LLM needs structured rescue advice.
"""

PROBLEMS = {
    # ── Taste issues ──────────────────────────────────────────────────────────
    "too salty": {
        "diagnosis": "Too much salt was added, or a salty ingredient (soy sauce, stock, cheese) over-contributed.",
        "fixes": [
            "Add a peeled raw potato to the dish and simmer 15 min — it absorbs excess salt, then remove it.",
            "Add an acid: a squeeze of lemon juice or a splash of vinegar balances saltiness.",
            "Add bulk: more unsalted vegetables, cooked grains, or unsalted broth to dilute.",
            "Add a pinch of sugar or honey to counteract the salt perception.",
            "Add a dairy element: unsalted cream, yogurt, or coconut milk rounds it out.",
        ],
        "prevention": "Always taste before adding salt, especially when using salty ingredients like soy sauce or stock cubes.",
    },
    "too spicy": {
        "diagnosis": "Too much chilli, pepper, or spice was added.",
        "fixes": [
            "Add dairy: yogurt, cream, coconut milk, or sour cream neutralises capsaicin effectively.",
            "Add sweetness: a teaspoon of sugar, honey, or sweet vegetables like carrots.",
            "Add bulk: more unseasoned rice, pasta, or vegetables to dilute the heat.",
            "Add acid: lime or lemon juice can cut through spice.",
            "Add a starch: potatoes or bread absorb heat well.",
        ],
        "prevention": "Add chilli gradually and taste as you go. Remember heat intensifies as it cooks.",
    },
    "too bland": {
        "diagnosis": "Under-seasoned or missing depth of flavour.",
        "fixes": [
            "Add salt gradually and taste — this is usually the primary fix.",
            "Add an acid: lemon juice, vinegar, or tomatoes brighten flat dishes dramatically.",
            "Add umami: soy sauce, fish sauce, miso paste, parmesan, or tomato paste.",
            "Add fresh herbs at the end: parsley, coriander, basil add brightness.",
            "Toast your spices dry in the pan for 30 seconds before using — it intensifies flavour.",
            "Add a fat finish: a knob of butter or drizzle of good olive oil at the end.",
        ],
        "prevention": "Season at every stage of cooking, not just at the end.",
    },
    "too sweet": {
        "diagnosis": "Too much sugar or sweet ingredients were added.",
        "fixes": [
            "Add acid: lemon juice or vinegar balances sweetness immediately.",
            "Add salt: a pinch of salt suppresses the perception of sweetness.",
            "Add bitterness: a small amount of coffee, dark chocolate, or bitter greens.",
            "Add bulk: unsweetened ingredients to dilute.",
        ],
        "prevention": "Add sugar in small amounts and taste as you go, especially with fruits that vary in sweetness.",
    },
    "too bitter": {
        "diagnosis": "Overcooked vegetables, burnt garlic, or bitter greens.",
        "fixes": [
            "Add salt: it suppresses bitterness perception significantly.",
            "Add sugar or honey: sweetness counteracts bitterness.",
            "Add fat: butter, cream, or oil coats the palate and reduces bitterness.",
            "Add acid: lemon juice can help balance.",
            "If garlic burnt: unfortunately best to start that element again — burnt garlic is hard to rescue.",
        ],
        "prevention": "Never let garlic go past golden. Blanch bitter greens before using.",
    },
    "too acidic": {
        "diagnosis": "Too much lemon, vinegar, tomatoes, or wine.",
        "fixes": [
            "Add sugar or honey: a small amount neutralises acidity.",
            "Add baking soda: a tiny pinch (1/4 tsp) neutralises acid in sauces — taste carefully.",
            "Add dairy: cream or butter softens acidic edges.",
            "Add bulk: more neutral ingredients to dilute.",
        ],
        "prevention": "Add acids at the end of cooking and taste before adding more.",
    },

    # ── Texture issues ────────────────────────────────────────────────────────
    "too thick": {
        "diagnosis": "Sauce or soup has reduced too much or had too much thickener.",
        "fixes": [
            "Add stock, water, or milk gradually while stirring over low heat.",
            "Add the liquid a little at a time to avoid over-thinning.",
            "For pasta sauce: use reserved pasta water — the starch helps it re-emulsify.",
        ],
        "prevention": "Keep a lid slightly ajar when reducing and check consistency regularly.",
    },
    "too thin": {
        "diagnosis": "Not enough thickening agent or too much liquid.",
        "fixes": [
            "Simmer uncovered on low heat to reduce and concentrate — stir frequently.",
            "Mix 1 tbsp cornstarch with 2 tbsp cold water, add slowly while stirring.",
            "Add a roux: cook equal parts butter and flour together, whisk into the sauce.",
            "Add pureed vegetables: blended potato, lentils, or beans add body naturally.",
            "For curry: add coconut milk or blended onion-tomato paste.",
        ],
        "prevention": "Add liquid gradually — you can always add more but can't take it away.",
    },
    "burnt": {
        "diagnosis": "Heat too high or left unattended too long.",
        "fixes": [
            "Do NOT scrape the burnt bottom — transfer everything to a new pot immediately.",
            "Do not stir the burnt bits into the food.",
            "Add fresh liquid and continue cooking in the new pot.",
            "Add a piece of bread on top for 5 min — it can absorb some burnt smell.",
            "Add a peeled raw potato to absorb burnt flavour, remove before serving.",
        ],
        "prevention": "Use medium-low heat for long cooks, stir regularly, and never leave the stove unattended.",
    },
    "mushy": {
        "diagnosis": "Overcooked vegetables, pasta, or rice.",
        "fixes": [
            "For vegetables: unfortunately overcooked veg can't be un-cooked. Blend into a soup or puree instead.",
            "For pasta: drain immediately, toss in olive oil to stop cooking, serve right away.",
            "For rice: spread on a baking tray and dry in a low oven (150°C) for 10 min.",
            "Turn mushy veg into a side puree with butter and seasoning — it becomes intentional.",
        ],
        "prevention": "Cook pasta and veg al dente — always test a minute before the recommended time.",
    },
    "undercooked": {
        "diagnosis": "Insufficient cooking time or temperature.",
        "fixes": [
            "Return to heat and continue cooking — check at 5 minute intervals.",
            "For chicken: ensure internal temperature reaches 75°C / 165°F — use a meat thermometer.",
            "For rice: add a splash of water, cover, and steam on lowest heat for 5 more minutes.",
            "For cake: cover with foil to prevent browning and return to oven.",
            "Never serve undercooked chicken, pork, or eggs — food safety first.",
        ],
        "prevention": "Use a timer, a thermometer for meats, and always test before serving.",
    },
    "lumpy": {
        "diagnosis": "Sauce, gravy, or batter not mixed properly.",
        "fixes": [
            "For sauce/gravy: use an immersion blender or strain through a sieve.",
            "For batter: whisk vigorously or use a hand mixer to break lumps.",
            "For mashed potatoes: heat gently and beat with butter and warm milk — don't overwork.",
            "Sieve flour before adding to wet ingredients next time.",
        ],
        "prevention": "Always sieve flour, add liquids gradually, and whisk constantly when making sauces.",
    },
    "curdled": {
        "diagnosis": "Dairy was added to a hot acid, or sauce overheated.",
        "fixes": [
            "Remove from heat immediately.",
            "Whisk vigorously — sometimes this brings it back together.",
            "Add a small amount of cold cream and whisk.",
            "For eggs: if slightly curdled, blend smooth and use in another application.",
            "Severely curdled sauces are hard to rescue — strain and use as a flavourful base.",
        ],
        "prevention": "Never boil cream sauces. Add dairy off heat or on very low heat. Temper eggs before adding to hot liquid.",
    },

    # ── Baking issues ─────────────────────────────────────────────────────────
    "cake didn't rise": {
        "diagnosis": "Old baking powder, over-mixed batter, or oven too hot.",
        "fixes": [
            "If still in oven: do not open the door — wait until set.",
            "If already baked flat: slice horizontally and layer with cream/jam to add height.",
            "Turn it into a trifle base or cake pops — flat cake still tastes great.",
            "Test baking powder: add 1 tsp to hot water — it should bubble vigorously.",
        ],
        "prevention": "Use fresh baking powder, don't over-mix after adding flour, and preheat oven properly.",
    },
    "cake sank": {
        "diagnosis": "Underbaked centre, too much leavening, or oven door opened early.",
        "fixes": [
            "If still warm: return to oven covered with foil at 150°C for 10-15 more minutes.",
            "If cooled: fill the sunken centre with whipped cream, fruit, or frosting — make it a feature.",
        ],
        "prevention": "Test with a skewer before removing from oven. Don't open oven in first 20 minutes.",
    },
    "bread didn't rise": {
        "diagnosis": "Yeast is dead, liquid too hot/cold, or not enough proving time.",
        "fixes": [
            "Test yeast: dissolve in warm water (37°C) with a pinch of sugar — should foam in 10 min.",
            "If dough is still raw: put in a warm place (oven with just the light on) for longer.",
            "Bake it anyway — it will be dense but still edible as flatbread.",
        ],
        "prevention": "Always proof yeast first. Use a thermometer for water temperature. Give enough proving time.",
    },
    "scrambled eggs rubbery": {
        "diagnosis": "Cooked on too high heat or for too long.",
        "fixes": [
            "Unfortunately rubbery eggs can't be rescued — the protein is set.",
            "Chop them and mix into fried rice or a breakfast burrito to mask the texture.",
        ],
        "prevention": "Cook scrambled eggs on lowest heat possible, stirring constantly. Remove from heat while still slightly wet.",
    },
}


def diagnose(user_text: str) -> str:
    """Find the best matching problem and return structured advice."""
    lo = user_text.lower()

    best_match = None
    best_score = 0

    for key in PROBLEMS:
        # Score by how many words of the key appear in the user text
        words = key.split()
        score = sum(1 for w in words if w in lo)
        if score > best_score:
            best_score = score
            best_match = key

    if not best_match or best_score == 0:
        return ""

    p = PROBLEMS[best_match]
    lines = [
        f"**Diagnosis:** {p['diagnosis']}",
        "",
        "**How to fix it:**",
    ]
    for i, fix in enumerate(p["fixes"], 1):
        lines.append(f"{i}. {fix}")
    lines += [
        "",
        f"**Prevention for next time:** {p['prevention']}",
    ]
    return "\n".join(lines)


# Trigger phrases that indicate a cooking error
ERROR_TRIGGERS = [
    "too salty", "too spicy", "too bland", "too sweet", "too bitter", "too acidic",
    "too thick", "too thin", "too watery", "burnt", "burned", "mushy", "soggy",
    "undercooked", "raw inside", "lumpy", "curdled", "split", "didn't rise",
    "not rising", "sank", "collapsed", "rubbery", "chewy", "dry", "overcooked",
    "help", "went wrong", "mistake", "error", "rescue", "fix", "save",
    "how do i fix", "what do i do", "i messed up", "it's not working",
]


def is_cooking_error(text: str) -> bool:
    lo = text.lower()
    return any(trigger in lo for trigger in ERROR_TRIGGERS)
