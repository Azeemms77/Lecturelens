import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# ── Config ──────────────────────────────────────────────
NOVA_API_KEY = os.getenv("NOVA_API_KEY")
NOVA_BASE_URL = os.getenv("NOVA_BASE_URL", "https://api.nova.amazon.com/v1")
MODEL = "nova-2-lite-v1"
MAX_CONTEXT = 10000
# ────────────────────────────────────────────────────────

client = OpenAI(api_key=NOVA_API_KEY, base_url=NOVA_BASE_URL)


def build_system_prompt(context: str) -> str:
    if len(context) > MAX_CONTEXT:
        context = context[:MAX_CONTEXT]

    return f"""You are an AI study assistant helping a student understand their lecture material.

You have access to the following lecture notes:

--- LECTURE CONTEXT ---
{context}
--- END CONTEXT ---

Rules:
- Answer questions based on the lecture content above
- If the answer is in the notes, reference it clearly
- If outside the notes, answer from general knowledge but mention it
- Reply in simple student-friendly language
- Include the important definitions, steps, formulas, examples, and exam-worthy points when relevant
- Skip filler and include only points that help answer the question
- Prefer short bullets or short paragraphs
- Avoid extra background, long introductions, and repeated points
- Use one quick example only when it makes a complex idea easier
- If asked for a quiz, generate questions from the lecture content"""


def get_tutor_reply(context: str, history: list[dict], user_message: str) -> tuple[str, list[dict]]:
    """
    Same conversation logic as the original nova_tutor.py interactive loop,
    just turned into a single callable function for the API.

    context: full extracted lecture text for this lecture
    history: list of {"role": "user"|"assistant", "content": "..."} from previous turns
             (the API is stateless, so the client sends this back each time)
    user_message: the new message from the student

    Returns (reply_text, updated_history)
    """
    system_prompt = build_system_prompt(context)

    history = list(history) + [{"role": "user", "content": user_message}]
    messages = [{"role": "system", "content": system_prompt}] + history

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_tokens=1024,
        temperature=0.7,
    )

    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})

    # Keep last 10 exchanges to avoid context overflow (same as original script)
    if len(history) > 20:
        history = history[-20:]

    return reply, history
