"""Auction API endpoints."""
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.app.dependencies import get_db
from src.db.crud.auction import AuctionCRUD
from src.models.enums import AuctionStatus, AuctionType
from src.models.schemas import AuctionListSchema, AuctionSchema
from src.utils.constants import DEFAULT_LIMIT, DEFAULT_PAGE

router = APIRouter(prefix="/auctions", tags=["auctions"])


@router.get("", response_model=AuctionListSchema)
async def list_auctions(
    db: Session = Depends(get_db),
    page: int = Query(DEFAULT_PAGE, ge=1),
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=100),
    status: Optional[AuctionStatus] = Query(None),
    auction_type: Optional[AuctionType] = Query(None),
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    sort_by: str = Query("-created_at"),
):
    """List auctions with filters and pagination.

    Query Parameters:
    - page: Page number (default: 1)
    - limit: Items per page (default: 20, max: 100)
    - status: Filter by status (scheduled, active, finished, etc)
    - auction_type: Filter by type (judicial, extrajudicial)
    - city: Filter by city name (partial match)
    - state: Filter by state code (e.g., SP, RJ)
    - min_price: Minimum price filter
    - max_price: Maximum price filter
    - sort_by: Sort field (e.g., -created_at, price_start)

    Returns:
    - data: List of auctions
    - total: Total number of auctions matching filters
    - page: Current page
    - per_page: Items per page
    """
    auctions, total = AuctionCRUD.list_auctions(
        session=db,
        page=page,
        limit=limit,
        status=status,
        auction_type=auction_type,
        city=city,
        state=state,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
    )

    return AuctionListSchema(
        data=[AuctionSchema.from_orm(a) for a in auctions],
        total=total,
        page=page,
        per_page=limit,
    )


@router.get("/{auction_id}", response_model=AuctionSchema)
async def get_auction(
    auction_id: UUID,
    db: Session = Depends(get_db),
):
    """Get auction details by ID.

    Args:
    - auction_id: UUID of the auction

    Returns:
    - Auction details with all fields and relationships
    """
    auction = AuctionCRUD.get_by_id(db, auction_id)
    if not auction:
        raise HTTPException(status_code=404, detail="Auction not found")

    return AuctionSchema.from_orm(auction)


@router.get("/search/text", response_model=AuctionListSchema)
async def search_auctions(
    q: str = Query(..., min_length=2),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Search auctions by text (title, description, address).

    Query Parameters:
    - q: Search query (minimum 2 characters)
    - limit: Maximum results (default: 20, max: 100)

    Returns:
    - List of matching auctions
    """
    results = AuctionCRUD.search_by_text(db, q, limit=limit)

    return AuctionListSchema(
        data=[AuctionSchema.from_orm(a) for a in results],
        total=len(results),
        page=1,
        per_page=limit,
    )


@router.get("/source/{source_id}", response_model=AuctionListSchema)
async def get_auctions_by_source(
    source_id: UUID,
    page: int = Query(1, ge=1),
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get all auctions from a specific source.

    Args:
    - source_id: UUID of the scraper source

    Returns:
    - List of auctions from that source
    """
    auctions = AuctionCRUD.get_by_source(db, source_id)

    # Pagination
    offset = (page - 1) * limit
    paginated = auctions[offset : offset + limit]

    return AuctionListSchema(
        data=[AuctionSchema.from_orm(a) for a in paginated],
        total=len(auctions),
        page=page,
        per_page=limit,
    )


@router.get("/active", response_model=AuctionListSchema)
async def get_active_auctions(
    days_ahead: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """Get active and upcoming auctions.

    Query Parameters:
    - days_ahead: Look ahead for upcoming auctions (default: 30 days)

    Returns:
    - List of currently active or soon-to-be-active auctions
    """
    auctions = AuctionCRUD.list_active_auctions(db, days_ahead=days_ahead)

    return AuctionListSchema(
        data=[AuctionSchema.from_orm(a) for a in auctions],
        total=len(auctions),
        page=1,
        per_page=len(auctions),
    )


@router.get("/stats/by-status", response_model=dict)
async def stats_by_status(
    db: Session = Depends(get_db),
):
    """Get auction count statistics by status.

    Returns:
    - Dictionary with status → count
    """
    stats = AuctionCRUD.count_by_status(db)
    return {"status_counts": stats}


@router.get("/stats/by-city", response_model=dict)
async def stats_by_city(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Get top cities by auction count.

    Query Parameters:
    - limit: Number of top cities to return

    Returns:
    - List of (city, count) tuples
    """
    cities = AuctionCRUD.count_by_city(db, limit=limit)
    return {
        "top_cities": [
            {"city": city, "count": count} for city, count in cities
        ]
    }
