import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

# ── Config ──────────────────────────────────────────────
NVIDIA_API_KEY = os.getenv("NVIDIA_QWEN_API_KEY")
INVOKE_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL = "qwen/qwen3-next-80b-a3b-instruct"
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
