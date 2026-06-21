import google.generativeai as genai
import sys
from pathlib import Path

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Config ──────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODEL = "gemini-2.0-flash"           # fast + free tier
MAX_CONTEXT    = 8000                          # chars from extracted text
# ────────────────────────────────────────────────────────

genai.configure(api_key=GEMINI_API_KEY)


def load_context(text_file: str) -> str:
    """Load extracted lecture text as context."""
    if not Path(text_file).exists():
        print(f"[WARN] Context file not found: {text_file}")
        return ""
    text = Path(text_file).read_text(encoding="utf-8")
    if len(text) > MAX_CONTEXT:
        text = text[:MAX_CONTEXT]
    print(f"[INFO] Loaded context: {len(text)} chars from {text_file}")
    return text


def build_system_prompt(context: str) -> str:
    """Build the system prompt with lecture context injected."""
    return f"""You are an AI tutor helping a student understand their lecture material.

You have access to the following lecture notes:

--- LECTURE CONTEXT START ---
{context}
--- LECTURE CONTEXT END ---

Your behavior:
- Answer questions based on the lecture content above
- If the answer is in the notes, cite it clearly
- If the question is outside the notes, answer from your general knowledge but mention it
- Keep answers concise but complete
- Use examples to explain complex concepts
- Encourage the student when they ask good questions
- If asked for a quiz, generate questions from the lecture content"""


def start_chat(context: str):
    """Start an interactive chat session with Gemini."""
    model = genai.GenerativeModel(
        model_name=MODEL,
        system_instruction=build_system_prompt(context)
    )

    chat = model.start_chat(history=[])

    print("\n" + "="*50)
    print("  LectureLens AI Tutor — Powered by Gemini")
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
            chat = model.start_chat(history=[])
            print("[INFO] Chat history cleared.\n")
            continue

        try:
            response = chat.send_message(user_input)
            print(f"\nTutor: {response.text}\n")
        except Exception as e:
            print(f"[ERROR] {e}\n")


# ── Main ─────────────────────────────────────────────────
if __name__ == "__main__":
    text_file = sys.argv[1] if len(sys.argv) > 1 else "extracted_text.txt"
    context   = load_context(text_file)
    start_chat(context)
