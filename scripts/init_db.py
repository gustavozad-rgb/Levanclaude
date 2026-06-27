#!/usr/bin/env python3
"""Initialize database with all tables."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from src.app.config import get_settings
from src.models.database import Base

settings = get_settings()


def init_db():
    """Create all tables in the database."""
    engine = create_engine(settings.database_url)
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully!")


if __name__ == "__main__":
    init_db()
