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
