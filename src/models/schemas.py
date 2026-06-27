"""Pydantic schemas for API requests/responses."""
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.models.enums import AuctionStatus, AuctionType, PropertyType, MovementType, Responsible


class PropertySchema(BaseModel):
    """Property schema."""
    area_m2: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    garage_spaces: Optional[int] = None
    year_built: Optional[int] = None
    condition: Optional[str] = None

    class Config:
        from_attributes = True


class AuctionSchema(BaseModel):
    """Auction schema."""
    id: Optional[UUID] = None
    external_id: str
    title: str
    description: Optional[str] = None
    status: AuctionStatus = AuctionStatus.SCHEDULED
    auction_type: AuctionType
    price_min: Optional[float] = None
    price_start: Optional[float] = None
    price_current: Optional[float] = None
    price_reserve: Optional[float] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zipcode: Optional[str] = None
    auction_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    property_type: Optional[PropertyType] = None
    property: Optional[PropertySchema] = None
    extra_data: Optional[dict[str, Any]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    scraped_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AuctionListSchema(BaseModel):
    """Auction list response schema."""
    data: list[AuctionSchema]
    total: int
    page: int
    per_page: int


class ScraperSourceSchema(BaseModel):
    """Scraper source schema."""
    id: Optional[UUID] = None
    name: str
    url: str
    source_type: str
    priority: int = 0
    enabled: bool = True
    adapter_type: str
    config: Optional[dict[str, Any]] = None
    last_scraped_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ScraperRunSchema(BaseModel):
    """Scraper run schema."""
    id: Optional[UUID] = None
    source_id: UUID
    status: str
    items_found: int = 0
    items_added: int = 0
    items_updated: int = 0
    items_errors: int = 0
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None

    class Config:
        from_attributes = True


class WatchlistCreateSchema(BaseModel):
    """Create watchlist item schema."""
    auction_id: UUID
    alert_rules: Optional[dict[str, Any]] = None


class FinancialMovementCreateSchema(BaseModel):
    """Create financial movement schema."""
    date: datetime
    asset: str
    movement_type: MovementType
    description: str
    responsible: Responsible
    value: float
    notes: Optional[str] = None
    extra_data: Optional[dict[str, Any]] = None


class FinancialMovementUpdateSchema(BaseModel):
    """Update financial movement schema."""
    date: Optional[datetime] = None
    asset: Optional[str] = None
    movement_type: Optional[MovementType] = None
    description: Optional[str] = None
    responsible: Optional[Responsible] = None
    value: Optional[float] = None
    notes: Optional[str] = None
    extra_data: Optional[dict[str, Any]] = None


class FinancialMovementSchema(BaseModel):
    """Financial movement response schema."""
    id: UUID
    date: datetime
    asset: str
    movement_type: MovementType
    description: str
    responsible: Responsible
    value: float
    balance: float
    notes: Optional[str] = None
    extra_data: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FinancialMovementListSchema(BaseModel):
    """Financial movement list response schema."""
    data: list[FinancialMovementSchema]
    total: int
    page: int
    per_page: int


class FinancialSummarySchema(BaseModel):
    """Financial summary schema."""
    total_aporte: float
    total_pagamento_cliente: float
    total_pagamento_levan: float
    current_balance: float
    movements_count: int


class WatchlistSchema(BaseModel):
    """Watchlist schema."""
    id: UUID
    user_id: str
    auction_id: UUID
    alert_rules: Optional[dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True
