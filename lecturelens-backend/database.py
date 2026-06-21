from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite for now — one file, zero setup.
# Later, swapping to Postgres is just changing this URL, e.g.:
# DATABASE_URL = "postgresql://user:password@localhost/lecturelens"
DATABASE_URL = "sqlite:///./lecturelens.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed only for SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency — gives each request its own DB session and closes it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
