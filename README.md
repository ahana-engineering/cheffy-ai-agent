# cheffy-ai-agent
Cheffy — Your AI Cooking Buddy. A multi-tool cooking agent built with Groq + Llama 3 and Streamlit.
**Cheffy is a one-stop AI cooking agent that guides both novice and experienced cooks — from planning a meal to rescuing one gone wrong.**

Built as a capstone for the **AI Agents: Intensive Vibe Coding Course** by Kaggle x Google.

🎥 [Watch the Demo](https://youtu.be/gFYHTmNxagU))

---

## The Problem

Deciding what to cook sounds simple until real constraints enter the picture. The moment more than one person is involved — a dinner party, a family meal, a wedding menu — food planning becomes a genuine constraint-satisfaction problem. Dietary restrictions, allergies, budgets, and personal taste all have to be reconciled at once.

Cooking also doesn't stop being hard once you start. Recipes go wrong — sauces split, dishes turn out too salty, cakes fail to rise — and most cooking apps go quiet the moment something fails.

Cheffy solves both halves: the planning complexity before cooking begins, and the recovery support when something goes wrong.

---

## What Cheffy Does

- **Recipe generation** from ingredients you already have
- **Menu planning** for any occasion — game night to 150-guest weddings
- **Multi-person dietary constraint resolution** — vegan, keto, gluten-free, nut allergy, pregnancy restrictions, all at once
- **Cooking rescue** — diagnoses and fixes 20+ kitchen mistakes in real time
- **Auto shopping list** — categorized by grocery section, exported as a checklist PDF
- **Themed PDF export** — menus, recipes, and shopping lists as professionally designed PDFs
- **Proactive suggestions** — agent recommends next steps instead of waiting to be asked
- **Voice accessibility** — reads responses aloud via browser text-to-speech
- **5 personality modes** — Default, Friends, Brooklyn Nine-Nine, Big Bang Theory, The Office

---

## Architecture

Cheffy is built as a tool-augmented conversational agent across five layers:

**Reasoning engine** — Llama 3.3 70B via Groq. Chosen over Gemini for inference speed — Groq's LPU hardware returns responses fast enough for a real-time cooking assistant.

**Tool layer** — regex-based tool calling. The model emits tags like `[NUTRITION: chicken breast]` in its response. The app detects these using pattern matching, runs the actual function, and substitutes the result back in before showing the user.

**Memory layer** — `memory.py` persists dietary preferences, cooking skill level, and liked recipes to disk between sessions.

**Output layer** — `pdf_generator.py` auto-parses menu and shopping list responses into fully themed PDFs. `shopping_list.py` extracts and categorizes ingredients.

**Agent flow** — user message → intent classifier → system prompt assembly → Llama 3.3 via Groq → tool resolution → suggestion extraction → PDF generation → UI render

---

## Architecture Diagram

![Cheffy Architecture](cheffy_architecture.png)

---

## File Structure

```
cheffy-ai-agent/
├── app.py              — Streamlit UI and main orchestrator
├── agent.py            — Terminal-based agent for testing
├── tools.py            — Web search, nutrition, dietary checker
├── troubleshooter.py   — Cooking error diagnosis and rescue
├── memory.py           — Persistent user preferences
├── shopping_list.py    — Ingredient extraction and categorization
├── pdf_generator.py    — Themed PDF rendering engine
├── personalities.py    — 5 personality mode definitions
├── themes.py           — CSS theming for each personality mode
└── .env.example        — Environment variable template
```

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/cheffy-ai-agent.git
cd cheffy-ai-agent
```

### 2. Install dependencies
```bash
pip install groq streamlit python-dotenv requests fpdf2
```

### 3. Add your API key
```bash
cp .env.example .env
```

Open `.env` and add:
```
GROQ_API_KEY=your_groq_api_key_here
```

Get your free Groq key at: https://console.groq.com

### 4. Run
```bash
streamlit run app.py
```

Open `http://localhost:8501` in Chrome or Edge.

---

## Test Prompts

**Basic recipe:**
```
I have eggs, rice, tomatoes and spices. What can I make for dinner?
```

**Multi-person dietary constraints:**
```
I'm hosting dinner for 6 people. Sarah is vegan and gluten intolerant. Mark is keto and allergic to nuts. Priya is vegetarian and lactose intolerant. James hates mushrooms and fish. Lisa is pregnant. Give me a complete menu for everyone with nutrition and dietary tags.
```

**Cooking rescue:**
```
My sambar is too sweet and watery. How do I fix it?
```

**Shopping list:**
```
Give me a chicken biryani recipe for 4 people then generate a shopping list.
```

---

## Personality Modes

| Mode | Theme | Vibe |
|---|---|---|
| Default | Dark navy + purple | Professional cooking assistant |
| Friends | Warm cream + orange | Central Perk Kitchen |
| Brooklyn Nine-Nine | Navy blue + cyan | NINE NINE! Detective kitchen |
| Big Bang Theory | Black + neon green | Sheldon-approved science cooking |
| The Office | Beige + brown | Dunder Mifflin Kitchen memo |

---

## Tech Stack

| Component | Technology |
|---|---|
| LLM | Llama 3.3 70B via Groq |
| UI | Streamlit |
| PDF generation | fpdf2 |
| Nutrition data | Open Food Facts API (free) |
| Memory | Local JSON persistence |

---

## License

CC-BY 4.0 — as required by the Kaggle Vibecoding Agents Capstone competition rules.
