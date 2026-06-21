# LectureLens Backend (Step 4 — FastAPI)

Wraps the 3 working scripts (`ocr_extract.py`, `qwen_generate.py`, `nova_tutor.py`)
behind a FastAPI app, with SQLite tracking each upload.

## Setup

```bash
cd lecturelens-backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

The `.env` file already has your real API keys copied in from the scripts you
shared — nothing else to configure. (If you ever push this folder to a public
GitHub repo, `.env` is already in `.gitignore` so it won't be committed — but
rotate the keys first if they were ever pasted somewhere public.)

## Run

```bash
uvicorn main:app --reload
```

Server runs at `http://127.0.0.1:8000`.
FastAPI gives you a free interactive test page at `http://127.0.0.1:8000/docs`
— you can try every route from the browser without writing any curl/Postman.

A `lecturelens.db` SQLite file will be created automatically on first run.

## Routes

### `POST /upload`
Upload a PDF. Runs OCR (PyMuPDF + NVIDIA VLM, same logic as `ocr_extract.py`),
stores extracted text in the DB, returns the lecture record (including its `id`).

### `GET /lectures/{lecture_id}`
Returns everything stored for that lecture: status, extracted text, summary,
flashcards.

### `POST /summary/{lecture_id}`
Generates the study summary via Qwen (same prompt as `qwen_generate.py`).
Returns the cached version on repeat calls instead of re-generating.

### `POST /flashcards/{lecture_id}`
Generates 15 flashcards via Qwen. Also cached after first generation.

### `POST /chat`
Body:
```json
{
  "lecture_id": 1,
  "message": "Explain backpropagation",
  "history": []
}
```
Returns `{ "reply": "...", "history": [...] }`. The API is stateless — your
frontend keeps the `history` array and sends it back each turn (this is
exactly how the original `nova_tutor.py` chat loop worked, just moved from a
local Python list to the client).

## Notes / things to know

- **Sync calls, on purpose**: NIM and Nova calls block the request thread.
  Fine for single-user dev. If multiple people upload/chat at once later,
  this is the first thing to convert to `async` + a background task queue.
- **Summary/flashcards run separately** here for simpler routes. Your original
  script ran them in parallel with `ThreadPoolExecutor` — if you want that
  speed-up back, we can add a `POST /generate/{lecture_id}` that does both at
  once and caches both, while keeping `/summary` and `/flashcards` as
  read-only lookups.
- **SQLite now, Postgres later**: `database.py` has one line
  (`DATABASE_URL`) to change when you're ready for Step 5 — everything else
  (`models.py`, all the queries in `main.py`) stays identical because it all
  goes through SQLAlchemy.
