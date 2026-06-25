"""Generic leiloeiro (auctioneer) scraper adapter."""
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from sqlalchemy.orm import Session

from src.models.database import Auction
from src.models.enums import AuctionStatus, AuctionType
from src.scrapers.base import BaseScraper
from src.scrapers.http_client import HTTPClient
from src.scrapers.parsers.data_normalizer import DataNormalizer
from src.scrapers.parsers.html_parser import HTMLParser
from src.utils.logger import logger


class LeiloeiroAdapter(BaseScraper):
    """Scraper adapter for generic leiloeiro (auctioneer) websites."""

    def __init__(
        self,
        source_id: str,
        base_url: str,
        config: dict[str, Any],
        session: Session,
    ):
        """Initialize leiloeiro adapter.

        Args:
            source_id: Unique source identifier
            base_url: Base URL of leiloeiro website
            config: Configuration dict with CSS selectors, etc
            session: Database session
        """
        super().__init__(source_id, session)
        self.base_url = base_url
        self.config = config
        self.http_client = HTTPClient()
        self.normalizer = DataNormalizer()

    def scrape(self) -> dict[str, Any]:
        """Scrape auctions from leiloeiro website.

        Returns:
            Dictionary with statistics about scraping run
        """
        logger.info(f"🚀 Starting scrape of {self.source_id}")

        stats = {
            "source_id": self.source_id,
            "items_found": 0,
            "items_added": 0,
            "items_updated": 0,
            "items_errors": 0,
            "started_at": datetime.utcnow(),
        }

        try:
            # Get list of auctions
            list_url = self.config.get("list_page", "/")
            full_url = self.base_url.rstrip("/") + list_url

            logger.info(f"📄 Fetching list from {full_url}")
            auctions = self._fetch_and_parse_list(full_url)
            stats["items_found"] = len(auctions)

            # Process each auction
            for auction_data in auctions:
                try:
                    # Normalize data
                    normalized = self._normalize_auction(auction_data)

                    # Check if already exists
                    existing = self.session.query(Auction).filter_by(
                        source_id=self.source_id,
                        external_id=normalized["external_id"],
                    ).first()

                    if existing:
                        # Update if changed
                        if self._has_changes(existing, normalized):
                            for key, value in normalized.items():
                                if key != "external_id":
                                    setattr(existing, key, value)
                            existing.updated_at = datetime.utcnow()
                            stats["items_updated"] += 1
                    else:
                        # Add new auction
                        normalized["source_id"] = self.source_id
                        new_auction = Auction(**normalized)
                        self.session.add(new_auction)
                        stats["items_added"] += 1

                except Exception as e:
                    logger.error(f"❌ Error processing auction: {e}")
                    stats["items_errors"] += 1
                    continue

            self.session.commit()
            stats["finished_at"] = datetime.utcnow()
            logger.info(
                f"✅ Scrape complete: {stats['items_found']} found, "
                f"{stats['items_added']} added, "
                f"{stats['items_updated']} updated"
            )

        except Exception as e:
            logger.error(f"❌ Scrape failed: {e}")
            self.session.rollback()
            stats["error"] = str(e)

        return stats

    def _fetch_and_parse_list(self, url: str) -> list[dict[str, Any]]:
        """Fetch and parse list of auctions.

        Args:
            url: URL to fetch

        Returns:
            List of raw auction dictionaries
        """
        content = self._fetch_page(url)
        if not content:
            return []

        return self._parse_page(content)

    def _fetch_page(self, url: str) -> Optional[str]:
        """Fetch a page from source.

        Args:
            url: URL to fetch

        Returns:
            Page content or None
        """
        return self.http_client.get_sync(url)

    def _parse_page(self, content: str) -> list[dict[str, Any]]:
        """Parse HTML and extract auctions.

        Args:
            content: HTML content

        Returns:
            List of auction dictionaries
        """
        parser = HTMLParser(content)
        auctions = []

        # Get list container selector from config
        list_container = self.config.get("selectors", {}).get(
            "list_container",
            ".auction-item",
        )
        selectors = self.config.get("selectors", {})

        # Find all auction elements
        elements = parser.find_elements(list_container)
        logger.info(f"Found {len(elements)} elements in list")

        for element in elements:
            auction = self._extract_auction_from_element(element, selectors)
            if auction:
                auctions.append(auction)

        return auctions

    def _extract_auction_from_element(
        self,
        element: Any,
        selectors: dict[str, str],
    ) -> Optional[dict[str, Any]]:
        """Extract auction data from HTML element.

        Args:
            element: BeautifulSoup element
            selectors: CSS selectors mapping

        Returns:
            Auction dictionary or None
        """
        try:
            # Parse element as if it's the root
            element_html = str(element)
            parser = HTMLParser(element_html)

            auction = {
                "external_id": str(uuid4()),  # Will be overridden
                "title": None,
                "price_start": None,
                "status": AuctionStatus.SCHEDULED,
                "auction_type": AuctionType.EXTRAJUDICIAL,
                "auction_date": None,
                "address": None,
                "city": None,
                "state": None,
            }

            # Extract fields using selectors
            if "title" in selectors:
                auction["title"] = parser.extract_text(
                    f":scope {selectors['title']}"
                )

            if "price" in selectors:
                price_text = parser.extract_text(
                    f":scope {selectors['price']}"
                )
                auction["price_start"] = (
                    self.normalizer.normalize_price(price_text)
                )

            if "date" in selectors:
                date_text = parser.extract_text(f":scope {selectors['date']}")
                auction["auction_date"] = self.normalizer.normalize_date(
                    date_text
                )

            if "status" in selectors:
                status_text = parser.extract_text(f":scope {selectors['status']}")
                auction["status"] = self.normalizer.normalize_status(status_text)

            if "location" in selectors:
                location_text = parser.extract_text(
                    f":scope {selectors['location']}"
                )
                if location_text:
                    addr_parts = self.normalizer.normalize_address(location_text)
                    auction.update(addr_parts)

            # Use title as external_id if available
            if auction["title"]:
                auction["external_id"] = (
                    auction["title"].replace(" ", "-").lower()[:50]
                )

            return auction if auction["title"] else None

        except Exception as e:
            logger.error(f"Error extracting auction element: {e}")
            return None

    def _normalize_auction(self, auction_data: dict[str, Any]) -> dict[str, Any]:
        """Normalize auction data.

        Args:
            auction_data: Raw auction data

        Returns:
            Normalized auction data
        """
        # Already mostly normalized in _extract_auction_from_element
        return auction_data

    def _has_changes(self, existing: Auction, new_data: dict[str, Any]) -> bool:
        """Check if auction data has meaningful changes.

        Args:
            existing: Existing auction record
            new_data: New auction data

        Returns:
            True if changed
        """
        # Check key fields that usually change
        for field in ["price_start", "price_current", "status", "auction_date"]:
            if field in new_data:
                old_value = getattr(existing, field, None)
                new_value = new_data.get(field)
                if old_value != new_value:
                    return True

        return False
