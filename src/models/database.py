"""SQLAlchemy database models."""
import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from src.models.enums import AuctionStatus, AuctionType, PropertyType, ScraperRunStatus, MovementType, Responsible

Base = declarative_base()


class ScrapedSource(Base):
    """Scraper source configuration."""
    __tablename__ = "scraped_sources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    url = Column(String(512), nullable=False)
    source_type = Column(String(50), nullable=False)
    priority = Column(Integer, default=0)
    enabled = Column(Integer, default=1)
    adapter_type = Column(String(100), nullable=False)
    config = Column(JSONB, nullable=True)
    last_scraped_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    scraper_runs = relationship("ScraperRun", back_populates="source")
    auctions = relationship("Auction", back_populates="source")


class Auction(Base):
    """Auction record."""
    __tablename__ = "auctions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id = Column(UUID(as_uuid=True), ForeignKey("scraped_sources.id"), nullable=False)
    external_id = Column(String(255), nullable=False)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(AuctionStatus), default=AuctionStatus.SCHEDULED)
    auction_type = Column(Enum(AuctionType), nullable=False)

    # Prices
    price_min = Column(Float, nullable=True)
    price_start = Column(Float, nullable=True)
    price_current = Column(Float, nullable=True)
    price_reserve = Column(Float, nullable=True)
    price_estimated = Column(Float, nullable=True)

    # Location
    address = Column(String(512), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(2), nullable=True)
    zipcode = Column(String(10), nullable=True)

    # Auction details
    auction_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    property_type = Column(Enum(PropertyType), nullable=True)

    # Metadata
    extra_data = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    scraped_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    source = relationship("ScrapedSource", back_populates="auctions")
    property = relationship("Property", back_populates="auction", uselist=False)
    versions = relationship("AuctionVersion", back_populates="auction", cascade="all, delete-orphan")

    __table_args__ = (
        # Unique constraint on source + external_id to prevent duplicates from same source
        ("unique_idx_source_external_id", "source_id", "external_id"),
    )


class Property(Base):
    """Property details (related to auction)."""
    __tablename__ = "properties"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    auction_id = Column(UUID(as_uuid=True), ForeignKey("auctions.id"), nullable=False)

    # Physical characteristics
    area_m2 = Column(Float, nullable=True)
    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Integer, nullable=True)
    garage_spaces = Column(Integer, nullable=True)

    # Details
    year_built = Column(Integer, nullable=True)
    condition = Column(String(50), nullable=True)
    extra_data = Column(JSONB, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    auction = relationship("Auction", back_populates="property")


class AuctionVersion(Base):
    """Version history of auction changes."""
    __tablename__ = "auction_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    auction_id = Column(UUID(as_uuid=True), ForeignKey("auctions.id"), nullable=False)

    # Track what changed
    changed_fields = Column(JSONB, nullable=True)
    old_values = Column(JSONB, nullable=True)
    new_values = Column(JSONB, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    auction = relationship("Auction", back_populates="versions")


class ScraperRun(Base):
    """Record of each scraper execution."""
    __tablename__ = "scraper_runs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_id = Column(UUID(as_uuid=True), ForeignKey("scraped_sources.id"), nullable=False)
    status = Column(Enum(ScraperRunStatus), default=ScraperRunStatus.PENDING)

    # Statistics
    items_found = Column(Integer, default=0)
    items_added = Column(Integer, default=0)
    items_updated = Column(Integer, default=0)
    items_errors = Column(Integer, default=0)

    # Metadata
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    extra_data = Column(JSONB, nullable=True)

    source = relationship("ScrapedSource", back_populates="scraper_runs")


class DuplicateGroup(Base):
    """Group of suspected duplicate auctions."""
    __tablename__ = "duplicate_groups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    primary_auction_id = Column(UUID(as_uuid=True), ForeignKey("auctions.id"), nullable=False)
    related_auction_ids = Column(JSONB, nullable=False)
    confidence_score = Column(Float, nullable=True)
    dedup_method = Column(String(50), nullable=True)
    manual_reviewed = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserWatchlist(Base):
    """User watchlist for auctions."""
    __tablename__ = "user_watchlists"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(255), nullable=False)
    auction_id = Column(UUID(as_uuid=True), ForeignKey("auctions.id"), nullable=False)
    alert_rules = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class FinancialMovement(Base):
    """Financial movement record."""
    __tablename__ = "financial_movements"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    date = Column(DateTime, nullable=False)
    asset = Column(String(255), nullable=False)  # Property/location (e.g., "CAMPO GRANDE", "DOURADOS")
    movement_type = Column(Enum(MovementType), nullable=False)
    description = Column(String(512), nullable=False)
    responsible = Column(Enum(Responsible), nullable=False)
    value = Column(Float, nullable=False)
    balance = Column(Float, nullable=False)  # Running balance
    notes = Column(Text, nullable=True)
    extra_data = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
