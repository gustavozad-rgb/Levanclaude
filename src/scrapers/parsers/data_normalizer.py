"""Data normalization and standardization."""
import re
from datetime import datetime
from typing import Any, Optional

from src.models.enums import AuctionStatus, AuctionType, PropertyType
from src.utils.logger import logger


class DataNormalizer:
    """Normalize and standardize auction data from various sources."""

    @staticmethod
    def normalize_price(price_str: str) -> Optional[float]:
        """Extract and normalize price from string.

        Examples:
            "R$ 100.000,00" → 100000.0
            "100000" → 100000.0
            "R$100mil" → 100000000.0
        """
        if not price_str:
            return None

        try:
            # Remove common prefixes
            price_str = price_str.replace("R$", "").strip()

            # Handle "mil" (thousand) and "milhão" (million)
            if "mil" in price_str.lower():
                if "milhão" in price_str.lower():
                    # "1 milhão" → 1000000
                    base = float(re.sub(r"[^\d.,]", "", price_str.split()[0]))
                    return base * 1_000_000
                else:
                    # "100 mil" → 100000
                    numbers = re.findall(r"[\d,]+", price_str)
                    if numbers:
                        base = float(numbers[0].replace(",", "."))
                        return base * 1000

            # Standard format: remove spaces, replace comma with dot
            price_str = price_str.replace(".", "").replace(",", ".").strip()
            return float(re.sub(r"[^\d.]", "", price_str))

        except (ValueError, AttributeError):
            logger.warning(f"Could not parse price: {price_str}")
            return None

    @staticmethod
    def normalize_address(address: str) -> dict[str, Optional[str]]:
        """Parse and normalize address into components.

        Returns:
            Dict with address, city, state, zipcode
        """
        if not address:
            return {
                "address": None,
                "city": None,
                "state": None,
                "zipcode": None,
            }

        # Trim whitespace
        address = address.strip()

        # Extract zipcode (CEP: XXXXX-XXX)
        zipcode = None
        zipcode_match = re.search(r"\d{5}-\d{3}", address)
        if zipcode_match:
            zipcode = zipcode_match.group()
            address = address.replace(zipcode, "").strip()

        # Extract state (last 2 uppercase letters before comma)
        state = None
        state_match = re.search(r"([A-Z]{2})\s*$", address)
        if state_match:
            state = state_match.group(1)
            address = address[: state_match.start()].strip()

        # Extract city (last part before state)
        city = None
        if "," in address:
            parts = address.rsplit(",", 1)
            city = parts[-1].strip()
            address = parts[0].strip()

        return {
            "address": address if address else None,
            "city": city,
            "state": state,
            "zipcode": zipcode,
        }

    @staticmethod
    def normalize_date(date_str: str) -> Optional[datetime]:
        """Parse and normalize date string.

        Supports formats:
            - "15 de julho de 2024"
            - "15/07/2024"
            - "2024-07-15"
            - "15-07-2024"
        """
        if not date_str:
            return None

        date_str = date_str.strip()

        # Portuguese month names
        months_pt = {
            "janeiro": 1,
            "fevereiro": 2,
            "março": 3,
            "abril": 4,
            "maio": 5,
            "junho": 6,
            "julho": 7,
            "agosto": 8,
            "setembro": 9,
            "outubro": 10,
            "novembro": 11,
            "dezembro": 12,
        }

        try:
            # Format: "15 de julho de 2024"
            for month_name, month_num in months_pt.items():
                if month_name in date_str.lower():
                    match = re.search(r"(\d{1,2})\s+de\s+" + month_name + r"\s+de\s+(\d{4})", date_str.lower())
                    if match:
                        day, year = int(match.group(1)), int(match.group(2))
                        return datetime(year, month_num, day)

            # Try standard formats
            for fmt in ["%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"]:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue

        except Exception as e:
            logger.warning(f"Could not parse date '{date_str}': {e}")

        return None

    @staticmethod
    def normalize_status(status_str: str) -> AuctionStatus:
        """Normalize auction status.

        Maps various status strings to standard statuses
        """
        if not status_str:
            return AuctionStatus.SCHEDULED

        status_lower = status_str.lower().strip()

        # Map variations to standard statuses
        status_map = {
            "ativo": AuctionStatus.ACTIVE,
            "em andamento": AuctionStatus.ACTIVE,
            "licitação aberta": AuctionStatus.ACTIVE,
            "aguardando": AuctionStatus.SCHEDULED,
            "agendado": AuctionStatus.SCHEDULED,
            "pausado": AuctionStatus.PAUSED,
            "suspenso": AuctionStatus.PAUSED,
            "finalizado": AuctionStatus.FINISHED,
            "encerrado": AuctionStatus.FINISHED,
            "concluído": AuctionStatus.FINISHED,
            "cancelado": AuctionStatus.CANCELLED,
            "retirado": AuctionStatus.WITHDRAWN,
        }

        for key, status in status_map.items():
            if key in status_lower:
                return status

        return AuctionStatus.SCHEDULED

    @staticmethod
    def normalize_property_type(property_type_str: str) -> Optional[PropertyType]:
        """Normalize property type."""
        if not property_type_str:
            return None

        type_lower = property_type_str.lower().strip()

        type_map = {
            "casa": PropertyType.RESIDENTIAL,
            "apartamento": PropertyType.RESIDENTIAL,
            "apto": PropertyType.RESIDENTIAL,
            "flat": PropertyType.RESIDENTIAL,
            "loja": PropertyType.COMMERCIAL,
            "sala": PropertyType.COMMERCIAL,
            "comercial": PropertyType.COMMERCIAL,
            "galpão": PropertyType.INDUSTRIAL,
            "industrial": PropertyType.INDUSTRIAL,
            "terreno": PropertyType.LAND,
            "lote": PropertyType.LAND,
            "gleba": PropertyType.LAND,
            "sobrado": PropertyType.RESIDENTIAL,
            "condomínio": PropertyType.RESIDENTIAL,
            "kitnet": PropertyType.RESIDENTIAL,
            "estúdio": PropertyType.RESIDENTIAL,
        }

        for key, prop_type in type_map.items():
            if key in type_lower:
                return prop_type

        return None

    @staticmethod
    def extract_area_m2(text: str) -> Optional[float]:
        """Extract area in m² from text.

        Examples:
            "65 m²" → 65.0
            "120m2" → 120.0
            "150,50 m²" → 150.5
        """
        if not text:
            return None

        try:
            match = re.search(r"([\d.,]+)\s*m[²2]", text, re.IGNORECASE)
            if match:
                area_str = match.group(1).replace(".", "").replace(",", ".")
                return float(area_str)
        except (ValueError, AttributeError):
            pass

        return None

    @staticmethod
    def extract_number(text: str, label: str) -> Optional[int]:
        """Extract number from text with label.

        Examples:
            "2 quartos" → 2
            "3 banheiros" → 3
        """
        if not text:
            return None

        try:
            pattern = rf"(\d+)\s*{label}"
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        except (ValueError, AttributeError):
            pass

        return None

    @staticmethod
    def clean_text(text: str) -> str:
        """Clean and normalize text.

        - Remove extra whitespace
        - Remove HTML entities
        - Strip special characters
        """
        if not text:
            return ""

        # Remove extra whitespace
        text = " ".join(text.split())

        # Remove common HTML entities
        text = text.replace("&nbsp;", " ")
        text = text.replace("&amp;", "&")
        text = text.replace("&quot;", '"')

        return text.strip()
