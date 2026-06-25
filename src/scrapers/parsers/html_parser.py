"""HTML parsing utilities using BeautifulSoup."""
from typing import Any, Optional

from bs4 import BeautifulSoup

from src.utils.logger import logger


class HTMLParser:
    """Parse HTML content and extract structured data."""

    def __init__(self, html_content: str):
        """Initialize HTML parser.

        Args:
            html_content: Raw HTML content
        """
        self.soup = BeautifulSoup(html_content, "html.parser")

    def extract_elements(
        self,
        selector: str,
        attribute: Optional[str] = None,
    ) -> list[str]:
        """Extract multiple elements by CSS selector.

        Args:
            selector: CSS selector
            attribute: HTML attribute to extract (e.g., 'href', 'src')
                      If None, returns text content

        Returns:
            List of extracted values
        """
        try:
            elements = self.soup.select(selector)
            if not elements:
                logger.warning(f"No elements found for selector: {selector}")
                return []

            results = []
            for element in elements:
                if attribute:
                    value = element.get(attribute)
                else:
                    value = element.get_text(strip=True)

                if value:
                    results.append(value)

            return results

        except Exception as e:
            logger.error(f"Error extracting elements with '{selector}': {e}")
            return []

    def extract_text(self, selector: str) -> Optional[str]:
        """Extract text from single element.

        Args:
            selector: CSS selector

        Returns:
            Text content or None
        """
        try:
            element = self.soup.select_one(selector)
            if element:
                return element.get_text(strip=True)
            return None

        except Exception as e:
            logger.error(f"Error extracting text with '{selector}': {e}")
            return None

    def extract_attribute(
        self,
        selector: str,
        attribute: str,
    ) -> Optional[str]:
        """Extract attribute from single element.

        Args:
            selector: CSS selector
            attribute: HTML attribute name (e.g., 'href', 'src', 'data-id')

        Returns:
            Attribute value or None
        """
        try:
            element = self.soup.select_one(selector)
            if element:
                return element.get(attribute)
            return None

        except Exception as e:
            logger.error(
                f"Error extracting attribute '{attribute}' "
                f"from '{selector}': {e}"
            )
            return None

    def extract_table(self) -> list[dict[str, str]]:
        """Extract data from HTML table.

        Returns:
            List of dicts representing table rows
        """
        try:
            table = self.soup.find("table")
            if not table:
                return []

            headers = []
            rows = []

            # Extract headers
            thead = table.find("thead")
            if thead:
                for th in thead.find_all("th"):
                    headers.append(th.get_text(strip=True))

            # Extract rows
            tbody = table.find("tbody") or table
            for tr in tbody.find_all("tr"):
                cells = tr.find_all("td")
                if cells:
                    row_data = {}
                    for i, cell in enumerate(cells):
                        key = headers[i] if i < len(headers) else f"col_{i}"
                        row_data[key] = cell.get_text(strip=True)
                    rows.append(row_data)

            return rows

        except Exception as e:
            logger.error(f"Error extracting table: {e}")
            return []

    def extract_json_ld(self) -> Optional[dict[str, Any]]:
        """Extract JSON-LD structured data.

        Returns:
            Parsed JSON-LD object or None
        """
        try:
            import json

            script_tag = self.soup.find(
                "script",
                {"type": "application/ld+json"},
            )
            if script_tag:
                return json.loads(script_tag.string)
            return None

        except Exception as e:
            logger.warning(f"Error extracting JSON-LD: {e}")
            return None

    def extract_meta(self, property_name: str) -> Optional[str]:
        """Extract meta tag content.

        Args:
            property_name: Meta property name (e.g., 'og:title', 'description')

        Returns:
            Meta content or None
        """
        try:
            # Try property attribute first (for og: tags)
            tag = self.soup.find("meta", {"property": property_name})
            if tag:
                return tag.get("content")

            # Try name attribute
            tag = self.soup.find("meta", {"name": property_name})
            if tag:
                return tag.get("content")

            return None

        except Exception as e:
            logger.error(f"Error extracting meta '{property_name}': {e}")
            return None

    def find_element(self, selector: str) -> Optional[Any]:
        """Find single element by selector.

        Args:
            selector: CSS selector

        Returns:
            BeautifulSoup element or None
        """
        try:
            return self.soup.select_one(selector)
        except Exception as e:
            logger.error(f"Error finding element '{selector}': {e}")
            return None

    def find_elements(self, selector: str) -> list[Any]:
        """Find multiple elements by selector.

        Args:
            selector: CSS selector

        Returns:
            List of BeautifulSoup elements
        """
        try:
            return self.soup.select(selector)
        except Exception as e:
            logger.error(f"Error finding elements '{selector}': {e}")
            return []

    @staticmethod
    def from_url(url: str) -> Optional["HTMLParser"]:
        """Create HTMLParser from URL (requires requests library).

        Args:
            url: URL to fetch

        Returns:
            HTMLParser instance or None if fetch fails
        """
        try:
            import requests

            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return HTMLParser(response.text)

        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
