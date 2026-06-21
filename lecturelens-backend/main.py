import json
import shutil
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import schemas
from database import Base, engine, get_db
from models import Lecture
from services.ocr_service import extract_text_from_pdf
from services.qwen_service import generate_flashcards, generate_summary
from services.tutor_service import get_tutor_reply

# Creates lecturelens.db and the lectures table on first run, if they don't exist yet.
Base.metadata.create_all(bind=engine)

UPLOAD_DIR = Path("storage/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Same truncation the original qwen_generate.py used before calling the model.
MAX_INPUT_CHARS = 8000

app = FastAPI(title="LectureLens API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your real frontend URL once you have one
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/upload", response_model=schemas.LectureOut)
def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Uploads a PDF, runs OCR extraction (PyMuPDF + NVIDIA VLM), and stores the result."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")

    lecture = Lecture(filename=file.filename, status="extracting")
    db.add(lecture)
    db.commit()
    db.refresh(lecture)

    save_path = UPLOAD_DIR / f"{lecture.id}_{file.filename}"
    with save_path.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        text = extract_text_from_pdf(str(save_path))
        lecture.extracted_text = text
        lecture.status = "extracted"
    except Exception as e:
        lecture.status = "failed"
        lecture.error_message = str(e)

    db.commit()
    db.refresh(lecture)
    return lecture


@app.get("/lectures/{lecture_id}", response_model=schemas.LectureOut)
def get_lecture(lecture_id: int, db: Session = Depends(get_db)):
    """Fetch everything stored for a lecture: status, extracted text, summary, flashcards."""
    lecture = db.get(Lecture, lecture_id)
    if not lecture:
        raise HTTPException(404, "Lecture not found")
    return lecture


@app.post("/summary/{lecture_id}")
def get_summary(lecture_id: int, db: Session = Depends(get_db)):
    """Generates (or returns cached) study summary for a lecture via Qwen."""
    lecture = db.get(Lecture, lecture_id)
    if not lecture or not lecture.extracted_text:
        raise HTTPException(404, "Lecture not found, or text not extracted yet")

    if lecture.summary:
        return {"lecture_id": lecture_id, "summary": lecture.summary, "cached": True}

    text = lecture.extracted_text[:MAX_INPUT_CHARS]
    try:
        summary = generate_summary(text)
    except Exception as e:
        raise HTTPException(502, f"Qwen summary generation failed: {e}")

    lecture.summary = summary
    db.commit()
    return {"lecture_id": lecture_id, "summary": summary, "cached": False}


@app.post("/flashcards/{lecture_id}")
def get_flashcards(lecture_id: int, db: Session = Depends(get_db)):
    """Generates (or returns cached) flashcards for a lecture via Qwen."""
    lecture = db.get(Lecture, lecture_id)
    if not lecture or not lecture.extracted_text:
        raise HTTPException(404, "Lecture not found, or text not extracted yet")

    if lecture.flashcards_json:
        return {"lecture_id": lecture_id, "flashcards": json.loads(lecture.flashcards_json), "cached": True}

    text = lecture.extracted_text[:MAX_INPUT_CHARS]
    try:
        cards = generate_flashcards(text)
    except Exception as e:
        raise HTTPException(502, f"Qwen flashcard generation failed: {e}")

    lecture.flashcards_json = json.dumps(cards)
    db.commit()
    return {"lecture_id": lecture_id, "flashcards": cards, "cached": False}


@app.post("/chat", response_model=schemas.ChatResponse)
def chat(req: schemas.ChatRequest, db: Session = Depends(get_db)):
    """Sends a message to the Nova tutor, using the lecture's extracted text as context."""
    lecture = db.get(Lecture, req.lecture_id)
    if not lecture or not lecture.extracted_text:
        raise HTTPException(404, "Lecture not found, or text not extracted yet")

    try:
        reply, updated_history = get_tutor_reply(
            context=lecture.extracted_text,
            history=[h.dict() for h in req.history],
            user_message=req.message,
        )
    except Exception as e:
        raise HTTPException(502, f"Tutor chat failed: {e}")

    return schemas.ChatResponse(reply=reply, history=updated_history)
