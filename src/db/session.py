"""Database session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.app.config import get_settings

settings = get_settings()

_engine = None
_SessionLocal = None


def get_engine():
    """Get or create database engine."""
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.database_url,
            echo=settings.sqlalchemy_echo,
            future=True,
        )
    return _engine


def get_session_factory():
    """Get or create session factory."""
    global _SessionLocal
    if _SessionLocal is None:
        engine = get_engine()
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=engine,
        )
    return _SessionLocal


engine = None  # Lazy loading
SessionLocal = None  # Will be set on first use


def __getattr__(name):
    """Lazy load database components."""
    if name == "engine":
        return get_engine()
    elif name == "SessionLocal":
        return get_session_factory()
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
