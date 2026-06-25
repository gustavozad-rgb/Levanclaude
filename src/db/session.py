"""Database session management."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.app.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url,
    echo=settings.sqlalchemy_echo,
    future=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)
