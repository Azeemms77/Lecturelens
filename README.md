# 🎓 LectureLens

An intelligent, AI-powered lecture study companion that transforms PDF lectures into interactive learning materials. Extract text from slide decks, generate concise summaries and flashcards, and interact with a personalized AI tutor that answers questions based directly on the lecture context.

---

## 🏗️ Project Architecture

LectureLens is structured as a fullstack application, with standalone command-line scripts for testing and direct interaction:

* **[lecturelens-frontend](file:///d:/lecturelens/lecturelens-frontend)**: A React user interface built with Vite and styled with custom, premium vanilla CSS.
* **[lecturelens-backend](file:///d:/lecturelens/lecturelens-backend)**: A FastAPI server that handles file uploads, runs hybrid OCR text extraction, manages database state, and integrates model APIs.
* **Root CLI Scripts**: Standalone utilities for executing various steps of the pipeline directly from the command line.

---

## 🚀 Getting Started

### 1. Configure Environment Variables

Create a `.env` file in the root directory and in the `lecturelens-backend/` directory to store your API keys.

> [!IMPORTANT]
> The `.env` files are ignored by git (`.gitignore` rules are configured). Never commit or push your actual API keys.

```env
# Root and Backend .env keys
NVIDIA_OCR_API_KEY=your_nvidia_ocr_key
NVIDIA_QWEN_API_KEY=your_nvidia_qwen_key
NVIDIA_NEMOTRON_API_KEY=your_nvidia_nemotron_key
NOVA_API_KEY=your_nova_api_key
NOVA_BASE_URL=https://api.nova.amazon.com/v1
GEMINI_API_KEY=your_gemini_api_key
```

### 2. Set Up the Backend

```bash
cd lecturelens-backend
python -m venv .venv
.venv\Scripts\activate      # On Windows
source .venv/bin/activate    # On macOS/Linux
pip install -r requirements.txt
uvicorn main:app --reload
```
The backend server will run at `http://127.0.0.1:8000`. You can access the interactive API docs at `http://127.0.0.1:8000/docs`.

### 3. Set Up the Frontend

```bash
cd lecturelens-frontend
npm install
npm run dev
```
The frontend will start at `http://localhost:5173`. Make sure the FastAPI backend is running first!

---

## 🛠️ Standalone CLI Scripts (Root Directory)

You can run these scripts directly in your terminal for isolated testing:

* **OCR Text Extraction (Vision-hybrid)**:
  ```bash
  python ocr_extract.py lecture_notes.pdf
  ```
  Extracts text from a PDF. It uses a vision-hybrid approach: fast PyMuPDF extraction for text-heavy pages, and NVIDIA's `llama-3.2-11b-vision-instruct` for image-heavy slides.
* **OCR via Nemotron (Vision model)**:
  ```bash
  python ocr_nemotron.py lecture_notes.pdf
  ```
  Extracts all text from a PDF using NVIDIA's `llama-3.2-90b-vision-instruct` model.
* **Qwen Generation (Summary & Flashcards)**:
  ```bash
  python qwen_generate.py extracted_text.txt
  ```
  Generates an academic study summary and 15 flashcards in parallel using `qwen/qwen3-next-80b-a3b-instruct` on NVIDIA NIM.
* **Gemini AI Tutor**:
  ```bash
  python gemini_tutor.py extracted_text.txt
  ```
  Starts an interactive command-line tutoring session powered by `gemini-2.0-flash`.
* **Nova AI Tutor**:
  ```bash
  python nova_tutor.py extracted_text.txt
  ```
  Starts an interactive command-line tutoring session powered by `nova-2-lite-v1`.

---

## ⚡ Tech Stack & Features

* **Frontend**: React, Vite, Vanilla CSS. Features a study-focused dark/ink and warm-paper theme, responsive layout, animated page transitions, and physical 3D-flipping flashcards.
* **Backend**: FastAPI, SQLAlchemy (SQLite database by default), PyMuPDF (fitz), and HTTPX.
* **Model Integrations**:
  * **NVIDIA NIM (Llama 3.2 VLMs)** for intelligent OCR page-by-page.
  * **NVIDIA NIM (Qwen 80B)** for summarization and flashcard generation.
  * **Amazon Nova & Google Gemini** for interactive student tutoring.