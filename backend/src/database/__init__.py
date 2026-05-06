"""Database initialization and management."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import os

from .models import Base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./eve_licenses.db"
)

# For production, use: postgresql://user:pass@host:5432/eve_licenses
# For development, use: sqlite:///./eve_licenses.db

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    poolclass=StaticPool if "sqlite" in DATABASE_URL else None,
    pool_pre_ping=True,  # Test connections before use
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Get database session for dependency injection."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully")


def reset_db():
    """Drop all tables (development only)."""
    Base.metadata.drop_all(bind=engine)
    init_db()
    print("Database reset successfully")
