import base64
import os
import time

import fitz
import httpx
from dotenv import load_dotenv

load_dotenv()

# ── Config ──────────────────────────────────────────────
NVIDIA_API_KEY = os.getenv("NVIDIA_OCR_API_KEY")
VLM_URL = "https://integrate.api.nvidia.com/v1/chat/completions"
VLM_MODEL = "meta/llama-3.2-11b-vision-instruct"

# If a page has fewer than this many characters from PyMuPDF,
# we assume it's image-heavy and send it to the vision model
TEXT_THRESHOLD = 80
# ────────────────────────────────────────────────────────


def extract_page_pymupdf(page) -> str:
    blocks = page.get_text("blocks")
    blocks = sorted(blocks, key=lambda b: (round(b[1] / 20), b[0]))
    lines = []
    for block in blocks:
        if block[6] != 0:
            continue
        text = block[4].strip()
        if text and len(text) > 3:  # skip page numbers and junk
            text = " ".join(line.strip() for line in text.splitlines() if line.strip())
            lines.append(text)
    return "\n".join(lines)


def page_to_base64(page) -> str:
    """Convert a PDF page to base64-encoded PNG for the vision model."""
    mat = fitz.Matrix(2, 2)  # 144 DPI — clear enough for VLM
    pix = page.get_pixmap(matrix=mat)
    return base64.b64encode(pix.tobytes("png")).decode("utf-8")


def extract_page_vlm(page, page_num: int) -> str:
    """Send a page image to NVIDIA NIM vision model and get text back."""
    img_b64 = page_to_base64(page)

    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": VLM_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Extract only the text visible in this lecture slide. "
                            "Do NOT describe any images, photos, or graphics. "
                            "Do NOT include image descriptions or labels like 'Slide Title' or 'Headings'. "
                            "Output ONLY the raw text content: title, bullet points, "
                            "headings, definitions, and any written content. "
                            "Preserve hierarchy with indentation. Nothing else."
                        ),
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{img_b64}"},
                    },
                ],
            }
        ],
        "max_tokens": 4096,
        "temperature": 0.0,
    }

    with httpx.Client(timeout=120) as client:
        response = client.post(VLM_URL, headers=headers, json=payload)

    if response.status_code != 200:
        print(f"  [!] VLM error {response.status_code}: {response.text[:200]}")
        return "[VLM EXTRACTION FAILED]"

    return response.json()["choices"][0]["message"]["content"]


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Hybrid extraction:
      - PyMuPDF for text-rich pages  (fast, free, no token limit)
      - NVIDIA NIM VLM for image-heavy pages (handles diagrams, photos)

    Same logic as the original ocr_extract.py script, just callable from the API.
    """
    print(f"[INFO] Opening: {pdf_path}")
    doc = fitz.open(pdf_path)
    total = len(doc)
    print(f"[INFO] Total pages: {total}")

    all_text = []
    vlm_count = 0
    pymupdf_count = 0

    for i in range(total):
        page = doc[i]
        pymupdf_text = extract_page_pymupdf(page)

        if len(pymupdf_text.strip()) >= TEXT_THRESHOLD:
            method = "PyMuPDF"
            final_text = pymupdf_text
            pymupdf_count += 1
        else:
            method = "VLM"
            print(f"[PAGE {i+1}/{total}] Low text ({len(pymupdf_text)} chars) → sending to NVIDIA NIM...")
            final_text = extract_page_vlm(page, i + 1)
            vlm_count += 1
            time.sleep(0.5)  # avoid rate limiting

        all_text.append(f"--- Page {i+1} ---\n{final_text}")
        print(f"[PAGE {i+1}/{total}] {method} done ({len(final_text)} chars)")

    doc.close()
    print(f"[SUMMARY] PyMuPDF pages: {pymupdf_count} | VLM pages: {vlm_count}")
    return "\n\n".join(all_text)
