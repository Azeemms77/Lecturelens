# LectureLens Frontend (Step 6 — React)

A Vite + React UI for the FastAPI backend from Step 4. No Tailwind, no
component library — plain CSS so every design decision is visible and easy
to tweak.

## Setup

```bash
cd lecturelens-frontend
npm install
npm run dev
```

Opens at `http://localhost:5173`. **Make sure the FastAPI backend is running
first** (`uvicorn main:app --reload` in the backend folder, on port 8000) —
the frontend talks to it directly at `http://127.0.0.1:8000` (set in
`src/api.js` if you ever need to change it).

## Structure

```
src/
├── api.js                    every call to the backend, in one place
├── App.jsx                   tab routing
├── styles.css                all design tokens + component styles
├── context/LectureContext.jsx  shares the active lecture + chat history across tabs
├── components/
│   ├── Header.jsx
│   └── Tabs.jsx
└── pages/
    ├── UploadPage.jsx         01 — upload a PDF, runs OCR
    ├── SummaryPage.jsx        02 — fetches/generates the Qwen summary
    ├── FlashcardsPage.jsx     03 — fetches/generates flashcards, flip-card UI
    └── ChatPage.jsx           04 — tutor chat, stateless (history sent each turn)
```

## How state flows

- Uploading a PDF returns the full lecture record (id, status, extracted
  text) from `/upload`. That gets stored in `LectureContext` and every other
  tab reads from it.
- Summary and flashcards are fetched once per lecture and cached in that
  same context object — switching tabs back and forth won't re-trigger the
  Qwen calls.
- Chat history lives in context too, as a plain array of
  `{role, content}` — exactly the shape your `/chat` endpoint expects back.
  The "optimistic" user message renders immediately; if the request fails,
  it's rolled back and the input isn't lost.

## Design notes

- **Palette**: dark ink background, warm "paper" cards, one amber
  highlighter accent — meant to feel like marking up real lecture notes,
  not a generic SaaS dashboard.
- **Tabs are numbered on purpose** — Upload → Summary → Flashcards → Tutor
  is a real sequence (you can't generate flashcards before extracting
  text), so the numbering carries information instead of just decorating.
- **Flashcards physically flip** with a torn-paper top edge (CSS
  `clip-path`, no images) — the one deliberately bold element on the page;
  everything else stays quiet so it doesn't compete.
- Respects `prefers-reduced-motion` (spinner and flip stop animating).

## Known gaps / next steps

- No auth yet — this is Step 7. Right now anyone hitting your backend's
  `/upload` can create lectures.
- No "history of past uploads" view — `GET /lectures/{id}` exists on the
  backend but nothing lists *all* lectures yet. Worth adding once Postgres
  is in the picture.
- Summary/flashcard generation each take their own request — if you later
  add a combined `/generate/{id}` endpoint that runs both in parallel
  (like the original `qwen_generate.py` did), the frontend would just call
  that once on the Summary tab and flashcards would already be ready.
