import requests
import json
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Config ──────────────────────────────────────────────
NVIDIA_API_KEY = os.getenv("NVIDIA_QWEN_API_KEY", "")
INVOKE_URL     = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = "qwen/qwen3-next-80b-a3b-instruct"

# Limit input text to avoid slow processing (8000 chars is plenty)
MAX_INPUT_CHARS = 8000
# ────────────────────────────────────────────────────────


def call_qwen(prompt: str, system: str = "", max_tokens: int = 2048) -> str:
    """Send a prompt to Qwen and return the response text."""
    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.6,
        "top_p": 0.95,
        "stream": False,
    }

    response = requests.post(INVOKE_URL, headers=headers, json=payload)
    if response.status_code != 200:
        raise RuntimeError(f"Qwen API error {response.status_code}: {response.text[:300]}")
    return response.json()["choices"][0]["message"]["content"]


def generate_summary(text: str) -> str:
    print("[QWEN] Generating summary...")
    t = time.time()
    system = "You are an academic study assistant. Create clear, structured study materials."
    prompt = f"""Generate a concise academic study summary from this lecture text with these sections:
1. OVERVIEW (2-3 sentences)
2. KEY CONCEPTS (bullet points with brief explanations)
3. IMPORTANT DEFINITIONS (Term: Definition)
4. EXAM NOTES (key points likely in exams)
5. POTENTIAL VIVA QUESTIONS (5 questions)

LECTURE TEXT:
{text}

Generate the summary:"""

    result = call_qwen(prompt, system, max_tokens=2048)
    print(f"[QWEN] Summary done in {time.time()-t:.1f}s")
    return result


def generate_flashcards(text: str) -> list:
    print("[QWEN] Generating flashcards...")
    t = time.time()
    system = "You are a flashcard generator. Respond with valid JSON only. No markdown, no extra text."
    prompt = f"""Generate 15 flashcards from this lecture text.
Return ONLY a JSON array like this:
[{{"question": "...", "answer": "..."}}, ...]

LECTURE TEXT:
{text}

JSON array:"""

    raw = call_qwen(prompt, system, max_tokens=2048)
    raw = raw.strip().strip("```json").strip("```").strip()

    try:
        cards = json.loads(raw)
        print(f"[QWEN] Flashcards done in {time.time()-t:.1f}s — {len(cards)} cards")
        return cards
    except json.JSONDecodeError:
        Path("flashcards_raw.txt").write_text(raw, encoding="utf-8")
        print("[QWEN] JSON parse failed — raw saved to flashcards_raw.txt")
        return []


# ── Main ─────────────────────────────────────────────────
if __name__ == "__main__":
    text_file = sys.argv[1] if len(sys.argv) > 1 else "extracted_text.txt"

    if not Path(text_file).exists():
        print(f"[ERROR] File not found: {text_file}")
        sys.exit(1)

    text = Path(text_file).read_text(encoding="utf-8")

    # Truncate to avoid slow processing — 8000 chars is enough context
    if len(text) > MAX_INPUT_CHARS:
        print(f"[INFO] Text truncated from {len(text)} → {MAX_INPUT_CHARS} chars for speed")
        text = text[:MAX_INPUT_CHARS]

    print(f"[INFO] Input: {len(text)} chars | Running summary + flashcards in PARALLEL\n")
    total_start = time.time()

    # ── Run both tasks simultaneously ──
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_summary    = executor.submit(generate_summary, text)
        future_flashcards = executor.submit(generate_flashcards, text)

        summary    = future_summary.result()
        flashcards = future_flashcards.result()

    total_time = time.time() - total_start
    print(f"\n[INFO] Total time: {total_time:.1f}s")

    # Save outputs
    Path("summary.txt").write_text(summary, encoding="utf-8")
    print("[DONE] Summary saved to: summary.txt")

    if flashcards:
        Path("flashcards.json").write_text(
            json.dumps(flashcards, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print("[DONE] Flashcards saved to: flashcards.json")

    # Preview
    print("\n── SUMMARY PREVIEW ──")
    print(summary[:500])
    print("\n── FLASHCARD PREVIEW (first 3) ──")
    for i, c in enumerate(flashcards[:3], 1):
        print(f"Q{i}: {c['question']}")
        print(f"A{i}: {c['answer']}\n")