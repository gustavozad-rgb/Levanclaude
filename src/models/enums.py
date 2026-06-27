"""Enumeration types for the application."""
from enum import Enum


class AuctionStatus(str, Enum):
    """Auction status enumeration."""
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    PAUSED = "paused"
    FINISHED = "finished"
    CANCELLED = "cancelled"
    WITHDRAWN = "withdrawn"


class AuctionType(str, Enum):
    """Auction type enumeration."""
    JUDICIAL = "judicial"
    EXTRAJUDICIAL = "extrajudicial"
    ADMINISTRATIVE = "administrative"
    VOLUNTARY = "voluntary"
    EXECUTIVE = "executive"


class PropertyType(str, Enum):
    """Property type enumeration."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    LAND = "land"
    MIXED = "mixed"
    OTHER = "other"


class ScraperRunStatus(str, Enum):
    """Scraper run status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class MovementType(str, Enum):
    """Financial movement type enumeration."""
    APORTE = "aporte"  # Capital contribution
    PAGAMENTO_CLIENTE = "pagamento_cliente"  # Payment to client
    PAGAMENTO_LEVAN = "pagamento_levan"  # Payment to Levan


class Responsible(str, Enum):
    """Responsible party enumeration."""
    THALES = "thales"
    EMPRESA = "empresa"
