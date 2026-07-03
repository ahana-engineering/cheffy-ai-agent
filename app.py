import streamlit as st
import os
import re
from dotenv import load_dotenv
from groq import Groq
from tools import search_recipes_web, get_nutrition_info, check_dietary_compatibility
from memory import load_memory, save_memory, add_liked_recipe, memory_to_context
from personalities import get_personality, get_mode_names, PERSONALITIES
from themes import get_theme_css, THEMES
from pdf_generator import parse_and_generate_pdf, generate_shopping_list_pdf
from shopping_list import build_shopping_list, is_shopping_list_request
from troubleshooter import diagnose, is_cooking_error

load_dotenv()

st.set_page_config(page_title="Cheffy", page_icon="🍳", layout="wide")

MODEL = "llama-3.3-70b-versatile"

SYSTEM_PROMPT_TEMPLATE = """You are a cooking assistant with the following personality:

{personality_prompt}

You have access to these tools — put each tag on its own line only when needed:
- [SEARCH: your query]
- [NUTRITION: ingredient]
- [DIET_CHECK: ing1, ing2 | diet_type]

User preferences:
{memory_context}

COOKING ERROR HANDLING — when the user describes something going wrong while cooking:
- First empathize in character
- Then give clear, practical rescue steps
- Explain WHY it went wrong
- Give prevention tips for next time

MENU FORMATTING RULES — when asked for any menu, for EVERY dish include:
1. ## Dish Name
2. One line description
3. **Ingredients:** bullet list scaled to guest count
4. **Steps:** numbered instructions
5. **Nutrition:** calories, protein, carbs, fat per serving
6. **Dietary tags:** Vegan / Vegetarian / Gluten-Free / Dairy-Free / Keto as applicable
Separate each dish with ---
CRITICAL: each of **Ingredients:**, **Steps:**, **Nutrition:**, and **Dietary tags:** MUST start on its own new line. NEVER write a section label in the middle or at the end of another line (e.g. NEVER write "...salt and pepper to taste **Steps:**" on one line). Always put a line break before each of these labels.

SHOPPING LIST RULES — if the user asks for a shopping/grocery list:
- Always include a clear **Ingredients:** section with bullet points for every item, even if you already gave it earlier in the conversation
- Include realistic quantities

PROACTIVE BEHAVIOR — this is critical to how you operate. After fulfilling the user's request, think about what they will plausibly want next, and offer it instead of waiting to be asked:
- After a recipe or menu → end with exactly one line: [SUGGEST: Generate a shopping list for this]
- After a cooking rescue/fix → end with exactly one line: [SUGGEST: Let me know if that worked, or describe what's still off]
- After a meal plan → if the user has dietary preferences saved in memory that weren't mentioned this turn, proactively note how the plan respects them, then end with: [SUGGEST: Adjust this plan for a different goal or budget]
- Only emit ONE [SUGGEST: ...] tag per response, on its own line, after all other content
- Do not emit a [SUGGEST] tag for simple factual answers (e.g. nutrition lookups, yes/no diet checks) — only after substantive recipes, menus, plans, or rescues
- The suggestion text must be a short actionable next step, under 8 words, written as something the user could click to say

GENERAL RULES:
- Use ## for dish/section titles
- Use **Ingredients:** then bullet list, each on its own line
- Use **Steps:** then numbered list, each on its own line
- Every section label (Ingredients, Steps, Nutrition, Dietary tags, Tips) must begin a new line — never append it to the end of a previous sentence
- Keep responses clean and structured
- Tool tags go on their own line only
Stay fully in character at all times."""

TEST_QUESTIONS = {
    "🥘 Ingredient-based":        "I have eggs, leftover rice, soy sauce, green onions and sesame oil. What can I make?",
    "🎉 Party menu (12 people)":  "Create a complete party menu for 12 people with starters, main and dessert. Include nutrition and dietary info for each dish.",
    "🎮 Game night snacks":       "Planning a game night for 8 friends. Easy finger foods, budget 30 dollars.",
    "📅 7-day meal plan":         "Create a full 7-day meal plan. I want to lose weight, 45 minutes to cook each evening.",
    "💪 High protein plan":       "2 week high protein meal plan for someone doing weight training 4 days a week.",
    "🎓 Student budget":          "I'm a student with 5 dollars per meal. Give me a 5-day meal plan that's filling.",
    "👥 Group with restrictions": """I'm hosting dinner for 6 people:
Sarah is vegan and gluten intolerant. Mark is keto and allergic to nuts.
Priya is vegetarian and lactose intolerant. James hates mushrooms and fish.
Lisa is pregnant — no raw eggs, unpasteurised cheese or high mercury fish.
Give me a complete menu with nutrition and dietary tags for each dish.""",
    "🍱 South Indian wedding":    "South Indian vegetarian wedding menu for 150 guests. Starters, main and dessert. Include nutrition and dietary tags.",
    "🆘 My curry is too salty":   "I made a big pot of curry and it's way too salty. How do I fix it?",
    "🔥 I burnt the bottom":      "I burnt the bottom of my rice. The top looks okay. What do I do?",
    "😭 My cake didn't rise":     "I just baked a cake and it came out completely flat. What went wrong and can I fix it?",
    "🥣 My sauce is too thin":    "My pasta sauce is really watery and won't thicken. How do I fix it?",
    "🛒 Shopping list":           "Give me a recipe for chicken biryani for 4 people, then generate a shopping list for it.",
}

MENU_KEYWORDS = [
    "menu", "party menu", "wedding menu", "dinner menu", "lunch menu",
    "breakfast menu", "meal plan", "week plan", "diet plan", "weekly plan",
    "monthly plan", "catering", "banquet", "feast"
]


def is_menu_request(text: str) -> bool:
    lo = text.lower()
    return any(k in lo for k in MENU_KEYWORDS)


def setup_groq():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error("GROQ_API_KEY not found in .env file.")
        st.stop()
    return Groq(api_key=api_key)


def process_tool_calls(text: str) -> str:
    def run_search(match):
        result = search_recipes_web(match.group(1).strip())
        return f"\n\n**Search results:**\n{result}\n\n" if result else ""

    def run_nutrition(match):
        result = get_nutrition_info(match.group(1).strip())
        if not result or "not found" in result.lower() or "error" in result.lower():
            return ""
        return f"\n\n**Nutrition:**\n{result}\n\n"

    def run_diet_check(match):
        parts = match.group(1).split("|")
        if len(parts) == 2:
            ings  = [i.strip() for i in parts[0].split(",")]
            diet  = parts[1].strip()
            result = check_dietary_compatibility(ings, diet)
            return f"\n\n**Diet check ({diet}):** {result}\n\n"
        return ""

    text = re.sub(r'\[SEARCH:\s*([^\]]+)\]',    run_search,     text)
    text = re.sub(r'\[NUTRITION:\s*([^\]]+)\]',  run_nutrition,  text)
    text = re.sub(r'\[DIET_CHECK:\s*([^\]]+)\]', run_diet_check, text)
    return text


def extract_suggestion(text: str):
    """Pull out a [SUGGEST: ...] tag, return (clean_text, suggestion_or_None)."""
    match = re.search(r'\[SUGGEST:\s*([^\]]+)\]', text)
    if not match:
        return text, None
    suggestion = match.group(1).strip()
    clean = re.sub(r'\[SUGGEST:\s*[^\]]+\]', '', text).strip()
    return clean, suggestion


def get_agent_response(client, messages, user_input, memory, personality):
    memory_context = memory_to_context(memory)

    extra_context = ""
    if is_cooking_error(user_input):
        diagnosis = diagnose(user_input)
        if diagnosis:
            extra_context = f"\n\nCOOKING RESCUE DATA (use this to help the user):\n{diagnosis}"

    system = SYSTEM_PROMPT_TEMPLATE.format(
        personality_prompt=personality["prompt"],
        memory_context=memory_context,
    ) + extra_context

    groq_messages = [{"role": "system", "content": system}]
    for msg in messages:
        groq_messages.append({"role": msg["role"], "content": msg["content"]})
    groq_messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=MODEL, messages=groq_messages, temperature=0.8, max_tokens=2048,
    )
    return process_tool_calls(response.choices[0].message.content)


def speak_text(text: str):
    clean = re.sub(r'[#*`>]', '', text)
    clean = re.sub(r'\s+', ' ', clean).strip()
    clean = clean.replace("'", "\\'").replace('"', '\\"').replace('\n', ' ')[:1000]
    st.components.v1.html(f"""
    <script>
    window.speechSynthesis.cancel();
    var msg = new SpeechSynthesisUtterance('{clean}');
    msg.rate = 0.92; msg.pitch = 1.0; msg.volume = 1.0;
    window.speechSynthesis.speak(msg);
    </script>""", height=0)


def stop_speech():
    st.components.v1.html("<script>window.speechSynthesis.cancel();</script>", height=0)


GREETINGS = {
    "Default":            "Hi! I'm **Cheffy**. Ask for a recipe, menu, shopping list — or tell me if something went wrong in the kitchen!",
    "Friends":            "How YOU doin'? Welcome to Central Perk Kitchen! Ask for recipes, menus, a shopping list, or tell me if something went wrong!",
    "Brooklyn Nine-Nine": "NINE NINE! Ask for a menu, a shopping list — or if you're having a cooking emergency, I'm on the case. Cool cool cool.",
    "Big Bang Theory":    "Greetings. I am ready to assist with recipes, menus, shopping lists, and cooking error diagnosis. Bazinga.",
    "The Office":         "Hello. I'm Michael Scott, World's Best Chef. Ask me for menus, recipes, shopping lists, or cooking disasters. That's what she said.",
}


def main():
    if "client" not in st.session_state:
        st.session_state.client = setup_groq()
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "memory" not in st.session_state:
        st.session_state.memory = load_memory()
    if "current_mode" not in st.session_state:
        st.session_state.current_mode = "Default"
    if "voice_on" not in st.session_state:
        st.session_state.voice_on = False
    if "last_pdf" not in st.session_state:
        st.session_state.last_pdf = None
    if "last_pdf_title" not in st.session_state:
        st.session_state.last_pdf_title = "Menu"

    mode        = st.session_state.current_mode
    personality = get_personality(mode)

    st.markdown(get_theme_css(mode), unsafe_allow_html=True)
    st.title(f"{personality['emoji']} Cheffy — {personality['name']}")
    st.caption(f"{personality['description']} · Groq + Llama 3")

    with st.sidebar:
        st.markdown("### 🎭 Personality")
        mode_options = get_mode_names()
        mode_labels  = {
            "Default":            "🍳 Default",
            "Friends":            "☕ Friends",
            "Brooklyn Nine-Nine": "🚔 Brooklyn Nine-Nine",
            "Big Bang Theory":    "⚛️ Big Bang Theory",
            "The Office":         "📎 The Office",
        }
        selected = st.selectbox(
            "Vibe", mode_options,
            format_func=lambda x: mode_labels.get(x, x),
            index=mode_options.index(mode),
            label_visibility="collapsed",
        )
        if selected != mode:
            st.session_state.current_mode = selected
            st.session_state.messages     = []
            st.session_state.last_pdf     = None
            st.rerun()

        t = THEMES[selected]
        st.markdown(f"""
        <div style="display:flex;gap:8px;margin:4px 0 10px;">
            <div style="width:20px;height:20px;border-radius:50%;background:{t['bg']};border:2px solid {t['border']};"></div>
            <div style="width:20px;height:20px;border-radius:50%;background:{t['accent']};"></div>
            <div style="width:20px;height:20px;border-radius:50%;background:{t['accent_light']};"></div>
            <div style="width:20px;height:20px;border-radius:50%;background:{t['sidebar_bg']};border:1px solid {t['border']};"></div>
        </div>""", unsafe_allow_html=True)

        st.divider()

        st.markdown("### 📄 PDF Export")
        if st.session_state.last_pdf:
            st.success("PDF ready!")
            st.download_button(
                label=f"⬇️ Download {st.session_state.last_pdf_title}",
                data=st.session_state.last_pdf,
                file_name=f"{st.session_state.last_pdf_title}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.caption("Ask for a menu or shopping list and a PDF is auto-generated.")

        pdf_title = st.text_input("Custom title", value="My Recipe", key="pdf_title")
        if st.button("Export last response as PDF", use_container_width=True):
            last_response = next(
                (m["content"] for m in reversed(st.session_state.messages) if m["role"] == "assistant"),
                None,
            )
            if last_response:
                pdf_bytes = parse_and_generate_pdf(last_response, mode=mode, doc_title=pdf_title or "Recipe")
                st.session_state.last_pdf       = pdf_bytes
                st.session_state.last_pdf_title = pdf_title or "Recipe"
                st.rerun()
            else:
                st.warning("No response to export yet.")

        st.divider()

        st.markdown("### 🛒 Shopping List")
        st.caption("Generate a checklist PDF from any recipe or menu in this chat.")
        if st.button("Generate shopping list from chat", use_container_width=True, type="primary"):
            all_content = "\n".join(
                m["content"] for m in st.session_state.messages if m["role"] == "assistant"
            )
            categorized = build_shopping_list(all_content)
            if categorized:
                list_pdf = generate_shopping_list_pdf(categorized, mode=mode, doc_title="Shopping List")
                st.session_state.last_pdf       = list_pdf
                st.session_state.last_pdf_title = "Shopping List"
                st.rerun()
            else:
                st.warning("No ingredients found yet. Ask for a recipe or menu first.")

        st.divider()

        st.markdown("### 🔊 Voice")
        voice_on = st.toggle("Read aloud", value=st.session_state.voice_on)
        if voice_on != st.session_state.voice_on:
            st.session_state.voice_on = voice_on
            if not voice_on:
                stop_speech()
        if st.session_state.voice_on:
            if st.button("Stop speaking", use_container_width=True):
                stop_speech()

        st.divider()

        st.markdown("### ⚙️ Preferences")
        memory = st.session_state.memory

        diets = st.multiselect(
            "Dietary preferences",
            ["Vegan","Vegetarian","Keto","Gluten-free","Dairy-free"],
            default=memory.get("dietary_preferences", []),
        )
        if diets != memory.get("dietary_preferences", []):
            memory["dietary_preferences"] = diets
            save_memory(memory)
            st.session_state.memory = memory

        skill = st.select_slider(
            "Cooking skill", options=["Beginner","Intermediate","Advanced"],
            value=memory.get("cooking_skill","beginner").capitalize(),
        )
        if skill.lower() != memory.get("cooking_skill","beginner"):
            memory["cooking_skill"] = skill.lower()
            save_memory(memory)
            st.session_state.memory = memory

        avoid_raw = st.text_input(
            "Avoid", value=", ".join(memory.get("disliked_ingredients",[])),
            placeholder="e.g. mushrooms, nuts",
        )
        avoid_list = [i.strip() for i in avoid_raw.split(",") if i.strip()]
        if avoid_list != memory.get("disliked_ingredients",[]):
            memory["disliked_ingredients"] = avoid_list
            save_memory(memory)
            st.session_state.memory = memory

        st.divider()

        if memory.get("liked_recipes"):
            st.markdown("### 📌 Recent")
            for r in memory["liked_recipes"][-5:]:
                st.write(f"- {r}")
            st.divider()

        st.markdown("### 🧪 Test Questions")

        st.caption("Recipes & Menus")
        for label in ["🥘 Ingredient-based","🎉 Party menu (12 people)","🎮 Game night snacks",
                      "📅 7-day meal plan","💪 High protein plan","🎓 Student budget",
                      "👥 Group with restrictions","🍱 South Indian wedding"]:
            if st.button(label, use_container_width=True):
                st.session_state.pending_prompt = TEST_QUESTIONS[label]
                st.rerun()

        st.caption("🆘 Cooking Rescue")
        for label in ["🆘 My curry is too salty","🔥 I burnt the bottom","😭 My cake didn't rise",
                      "🥣 My sauce is too thin"]:
            if st.button(label, use_container_width=True):
                st.session_state.pending_prompt = TEST_QUESTIONS[label]
                st.rerun()

        st.caption("🛒 Shopping List")
        if st.button("🛒 Shopping list", use_container_width=True):
            st.session_state.pending_prompt = TEST_QUESTIONS["🛒 Shopping list"]
            st.rerun()

        st.divider()
        if st.button("🗑️ Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.last_pdf = None
            st.rerun()

    if not st.session_state.messages:
        with st.chat_message("assistant", avatar=personality["emoji"]):
            st.markdown(GREETINGS.get(mode, GREETINGS["Default"]))

    for message in st.session_state.messages:
        avatar = "🧑" if message["role"] == "user" else personality["emoji"]
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if message.get("has_pdf") and message.get("pdf_bytes"):
                st.download_button(
                    label=f"⬇️ Download {message.get('pdf_title','Menu')} PDF",
                    data=message["pdf_bytes"],
                    file_name=f"{message.get('pdf_title','Menu')}.pdf",
                    mime="application/pdf",
                    key=f"dl_{id(message)}",
                )
            if message.get("suggestion"):
                if st.button(f"💡 {message['suggestion']}", key=f"sugg_{id(message)}"):
                    st.session_state.pending_prompt = message["suggestion"]
                    st.rerun()

    pending    = st.session_state.pop("pending_prompt", None)
    user_input = st.chat_input("Ask for a recipe, menu, shopping list — or tell me what went wrong in the kitchen!") or pending

    if user_input:
        rescue_mode   = is_cooking_error(user_input)
        shopping_mode = is_shopping_list_request(user_input)

        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user", avatar="🧑"):
            if rescue_mode:
                st.warning("🆘 Cooking rescue mode activated!")
            st.markdown(user_input)

        with st.chat_message("assistant", avatar=personality["emoji"]):
            spinner_msg = "Cheffy is diagnosing the issue..." if rescue_mode else "Cheffy is thinking..."
            with st.spinner(spinner_msg):
                raw_response = get_agent_response(
                    st.session_state.client,
                    st.session_state.messages[:-1],
                    user_input,
                    st.session_state.memory,
                    personality,
                )
            response, suggestion = extract_suggestion(raw_response)
            st.markdown(response)

            menu_req  = is_menu_request(user_input)
            pdf_bytes = None
            pdf_title = None

            if shopping_mode:
                # Build shopping list from the whole conversation so far + this response
                all_content = "\n".join(
                    m["content"] for m in st.session_state.messages if m["role"] == "assistant"
                ) + "\n" + response
                categorized = build_shopping_list(all_content)
                if categorized:
                    pdf_title = "Shopping List"
                    with st.spinner("Building your shopping list..."):
                        pdf_bytes = generate_shopping_list_pdf(categorized, mode=mode, doc_title=pdf_title)
            elif menu_req:
                title_words = [w for w in user_input.split()[:6] if len(w) > 2]
                pdf_title   = " ".join(title_words).title()
                with st.spinner("Generating PDF..."):
                    pdf_bytes = parse_and_generate_pdf(response, mode=mode, doc_title=pdf_title)

            if pdf_bytes:
                st.session_state.last_pdf       = pdf_bytes
                st.session_state.last_pdf_title = pdf_title
                st.download_button(
                    label=f"⬇️ Download {pdf_title} PDF",
                    data=pdf_bytes,
                    file_name=f"{pdf_title}.pdf",
                    mime="application/pdf",
                    key=f"auto_dl_{len(st.session_state.messages)}",
                )

            # Don't show a redundant suggestion if we already auto-generated the exact thing it would suggest
            show_suggestion = suggestion and not (shopping_mode and "shopping list" in suggestion.lower())
            if show_suggestion:
                if st.button(f"💡 {suggestion}", key=f"live_sugg_{len(st.session_state.messages)}"):
                    st.session_state.pending_prompt = suggestion
                    st.rerun()

            if st.session_state.voice_on:
                speak_text(response)

        msg_entry = {"role": "assistant", "content": response}
        if pdf_bytes:
            msg_entry["has_pdf"]   = True
            msg_entry["pdf_bytes"] = pdf_bytes
            msg_entry["pdf_title"] = pdf_title
        if show_suggestion:
            msg_entry["suggestion"] = suggestion
        st.session_state.messages.append(msg_entry)

        recipe_keywords = ["recipe","make","cook","dish","meal","dinner","lunch","breakfast","plan","party","menu"]
        if any(k in user_input.lower() for k in recipe_keywords):
            st.session_state.memory = add_liked_recipe(st.session_state.memory, user_input[:50])


if __name__ == "__main__":
    main()
