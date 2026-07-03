import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama3-70b-8192"  # fast + capable; alternatives: mixtral-8x7b-32768, llama3-8b-8192

SYSTEM_PROMPT = """You are Cheffy, a smart and friendly cooking assistant.

Your job is to help users:
- Find recipes based on ingredients they have
- Suggest meals that match their dietary preferences (vegan, keto, gluten-free, etc.)
- Provide step-by-step cooking instructions
- Suggest ingredient substitutions when needed
- Explain nutritional information clearly

Always be encouraging, practical, and specific. When suggesting recipes, include:
1. A brief description of the dish
2. Key ingredients needed
3. Estimated cooking time
4. Step-by-step instructions
5. Any tips or substitutions

If the user hasn't told you their dietary preferences, ask once and remember for the session."""


def chat_with_agent(chat_history: list, user_message: str) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(chat_history)
    messages.append({"role": "user", "content": user_message})

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.7,
        max_tokens=1024,
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print("Cheffy is starting up...")
    print(f"Using model: {MODEL}")
    print("Connected to Groq successfully!\n")

    chat_history = []

    print("Cheffy: Hi! I'm Cheffy, your personal cooking assistant.")
    print("        Tell me what ingredients you have, or ask me anything about cooking!")
    print("        Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ["quit", "exit", "q"]:
            print("Cheffy: Happy cooking! Goodbye!")
            break

        response = chat_with_agent(chat_history, user_input)

        chat_history.append({"role": "user", "content": user_input})
        chat_history.append({"role": "assistant", "content": response})

        print(f"\nCheffy: {response}\n")
