import base64
import json
import httpx
import sys
from pathlib import Path

import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ── Config ──────────────────────────────────────────────
NVIDIA_API_KEY = os.getenv("NVIDIA_NEMOTRON_API_KEY", "")
NIM_OCR_URL    = "https://integrate.api.nvidia.com/v1/chat/completions"
MODEL          = "nvidia/llama-3.2-90b-vision-instruct"   # vision model used for OCR
# ────────────────────────────────────────────────────────


def pdf_to_base64(pdf_path: str) -> str:
    """Read a PDF file and return its base64-encoded string."""
    with open(pdf_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Send a PDF to NVIDIA NIM vision model and extract all text content.
    Returns the extracted text as a string.
    """
    print(f"[OCR] Reading file: {pdf_path}")
    b64_pdf = pdf_to_base64(pdf_path)

    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Content-Type": "application/json",
    }

    # NVIDIA vision models accept base64 images; for PDFs we send page by page.
    # For simplicity here we treat the whole PDF as a document asset.
    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an OCR engine. Extract ALL text from this document "
                            "exactly as it appears. Preserve headings, bullet points, "
                            "paragraphs, and tables. Do not summarize or skip anything. "
                            "Output only the extracted text, nothing else."
                        ),
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:application/pdf;base64,{b64_pdf}"
                        },
                    },
                ],
            }
        ],
        "max_tokens": 4096,
        "temperature": 0.0,   # deterministic output for OCR
    }

    print("[OCR] Sending request to NVIDIA NIM...")
    with httpx.Client(timeout=120) as client:
        response = client.post(NIM_OCR_URL, headers=headers, json=payload)

    if response.status_code != 200:
        print(f"[OCR] Error {response.status_code}: {response.text}")
        raise RuntimeError(f"NVIDIA API error: {response.status_code}")

    data = response.json()
    extracted_text = data["choices"][0]["message"]["content"]
    print(f"[OCR] Extraction complete. Characters extracted: {len(extracted_text)}")
    return extracted_text


def save_extracted_text(text: str, output_path: str = "extracted_text.txt"):
    """Save extracted text to a file."""
    Path(output_path).write_text(text, encoding="utf-8")
    print(f"[OCR] Saved to: {output_path}")


# ── Main ─────────────────────────────────────────────────
if __name__ == "__main__":
    # Usage: python ocr_nemotron.py path/to/your.pdf
    if len(sys.argv) < 2:
        print("Usage: python ocr_nemotron.py <path_to_pdf>")
        print("Example: python ocr_nemotron.py lecture_notes.pdf")
        sys.exit(1)

    pdf_file = sys.argv[1]

    if not Path(pdf_file).exists():
        print(f"[ERROR] File not found: {pdf_file}")
        sys.exit(1)

    extracted = extract_text_from_pdf(pdf_file)

    # Print first 500 chars as preview
    print("\n── EXTRACTED TEXT PREVIEW ──")
    print(extracted[:500])
    print("...")

    # Save full output
    save_extracted_text(extracted, "extracted_text.txt")
