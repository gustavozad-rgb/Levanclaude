"""Logging configuration."""
import logging
import sys

from src.app.config import get_settings

settings = get_settings()


def setup_logging() -> logging.Logger:
    """Set up logging configuration."""
    logger = logging.getLogger("auction_scraper")
    logger.setLevel(getattr(logging, settings.log_level))

    # Console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, settings.log_level))

    # Formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)

    logger.addHandler(handler)

    return logger


logger = setup_logging()
