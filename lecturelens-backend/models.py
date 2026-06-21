from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from database import Base


class Lecture(Base):
    __tablename__ = "lectures"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)

    # uploaded -> extracting -> extracted -> failed
    status = Column(String, default="uploaded")

    extracted_text = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    flashcards_json = Column(Text, nullable=True)  # stored as JSON string

    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
