"""Base scraper abstract class."""
from abc import ABC, abstractmethod
from typing import Any, Optional

from sqlalchemy.orm import Session


class BaseScraper(ABC):
    """Abstract base class for all scrapers."""

    def __init__(self, source_id: str, session: Session):
        """Initialize scraper.

        Args:
            source_id: Unique identifier for the scraper source
            session: SQLAlchemy database session
        """
        self.source_id = source_id
        self.session = session

    @abstractmethod
    def scrape(self) -> dict[str, Any]:
        """Scrape data from source.

        Returns:
            Dictionary with scraping results and statistics
        """
        pass

    @abstractmethod
    def _fetch_page(self, url: str) -> Optional[str]:
        """Fetch a single page from source.

        Args:
            url: URL to fetch

        Returns:
            Page content as string, or None if failed
        """
        pass

    @abstractmethod
    def _parse_page(self, content: str) -> list[dict[str, Any]]:
        """Parse HTML/content and extract auctions.

        Args:
            content: Page content to parse

        Returns:
            List of auction dictionaries
        """
        pass

    @abstractmethod
    def _normalize_auction(self, auction_data: dict[str, Any]) -> dict[str, Any]:
        """Normalize/standardize auction data.

        Args:
            auction_data: Raw auction data from parser

        Returns:
            Normalized auction data
        """
        pass
