"""Database engine, session factory and the request-scoped session dependency."""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tasks.db")

# SQLite blocks cross-thread use by default; FastAPI may use several threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Base class for all database tables."""


def get_db():
    """Give each request its own session and close it afterwards."""
    with SessionLocal() as db:
        yield db
