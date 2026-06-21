from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class LectureOut(BaseModel):
    id: int
    filename: str
    status: str
    extracted_text: Optional[str] = None
    summary: Optional[str] = None
    flashcards_json: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True  # lets this read straight from the SQLAlchemy model


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    lecture_id: int
    message: str
    history: List[ChatMessage] = []  # client sends back history each turn (stateless API)


class ChatResponse(BaseModel):
    reply: str
    history: List[ChatMessage]
