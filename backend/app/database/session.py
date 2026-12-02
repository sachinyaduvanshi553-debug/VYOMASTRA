"""SQLAlchemy database engine and session management."""
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from app.config import get_settings

settings = get_settings()

connect_args = {"check_same_thread": False} if settings.is_sqlite else {}

engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure closure."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create database tables if they do not exist."""
    from app.models import mission, vehicle  # noqa: F401
    Base.metadata.create_all(bind=engine)


def check_db_health() -> dict:
    """Verify database connectivity without exposing credentials."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {
            "status": "connected",
            "backend": "sqlite" if settings.is_sqlite else "postgresql",
        }
    except Exception as exc:
        return {
            "status": "unavailable",
            "backend": "sqlite" if settings.is_sqlite else "postgresql",
            "error": type(exc).__name__,
        }
