from openai import OpenAI
import sys
from pathlib import Path

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Config ──────────────────────────────────────────────
NOVA_API_KEY = os.getenv("NOVA_API_KEY", "")
BASE_URL     = os.getenv("NOVA_BASE_URL", "https://api.nova.amazon.com/v1")  # Nova free tier OpenAI-compatible endpoint
MODEL        = "nova-2-lite-v1"           # correct model name for free tier
MAX_CONTEXT  = 10000
# ────────────────────────────────────────────────────────

client = OpenAI(api_key=NOVA_API_KEY, base_url=BASE_URL)


def load_context(text_file: str) -> str:
    if not Path(text_file).exists():
        print(f"[WARN] Context file not found: {text_file}")
        return ""
    text = Path(text_file).read_text(encoding="utf-8")
    if len(text) > MAX_CONTEXT:
        text = text[:MAX_CONTEXT]
    print(f"[INFO] Loaded {len(text)} chars of lecture context")
    return text


def build_system_prompt(context: str) -> str:
    return f"""You are an AI tutor helping a student understand their lecture material.

You have access to the following lecture notes:

--- LECTURE CONTEXT ---
{context}
--- END CONTEXT ---

Rules:
- Answer questions based on the lecture content above
- If the answer is in the notes, reference it clearly
- If outside the notes, answer from general knowledge but mention it
- Keep answers concise and clear
- Use examples to explain complex concepts
- If asked for a quiz, generate questions from the lecture content"""


def start_chat(context: str):
    history = []
    system_prompt = build_system_prompt(context)

    print("\n" + "="*50)
    print("  LectureLens AI Tutor — Powered by Amazon Nova")
    print("="*50)
    print("Type your question and press Enter.")
    print("Commands: 'quit' to exit | 'clear' to reset chat\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[Tutor] Goodbye! Good luck with your studies!")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("[Tutor] Goodbye! Good luck with your studies!")
            break

        if user_input.lower() == "clear":
            history = []
            print("[INFO] Chat history cleared.\n")
            continue

        try:
            history.append({"role": "user", "content": user_input})

            messages = [{"role": "system", "content": system_prompt}] + history

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=1024,
                temperature=0.7,
            )

            reply = response.choices[0].message.content
            print(f"\nTutor: {reply}\n")

            history.append({"role": "assistant", "content": reply})

            # Keep last 10 exchanges to avoid context overflow
            if len(history) > 20:
                history = history[-20:]

        except Exception as e:
            print(f"[ERROR] {e}\n")


# ── Main ─────────────────────────────────────────────────
if __name__ == "__main__":
    text_file = sys.argv[1] if len(sys.argv) > 1 else "extracted_text.txt"
    context   = load_context(text_file)
    start_chat(context)