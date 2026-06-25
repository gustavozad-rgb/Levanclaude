"""CRUD operations for auctions."""
from datetime import datetime, timedelta
from typing import Optional
from uuid import UUID

from sqlalchemy import and_, desc, or_
from sqlalchemy.orm import Session

from src.models.database import Auction, Property
from src.models.enums import AuctionStatus, AuctionType, PropertyType
from src.models.schemas import AuctionSchema
from src.utils.constants import DEFAULT_LIMIT, DEFAULT_PAGE


class AuctionCRUD:
    """CRUD operations for Auction model."""

    @staticmethod
    def get_by_id(session: Session, auction_id: UUID) -> Optional[Auction]:
        """Get auction by ID."""
        return session.query(Auction).filter(Auction.id == auction_id).first()

    @staticmethod
    def get_by_external_id(
        session: Session,
        source_id: UUID,
        external_id: str,
    ) -> Optional[Auction]:
        """Get auction by source and external ID."""
        return session.query(Auction).filter(
            and_(
                Auction.source_id == source_id,
                Auction.external_id == external_id,
            )
        ).first()

    @staticmethod
    def list_auctions(
        session: Session,
        page: int = DEFAULT_PAGE,
        limit: int = DEFAULT_LIMIT,
        status: Optional[AuctionStatus] = None,
        auction_type: Optional[AuctionType] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        sort_by: str = "-created_at",
    ) -> tuple[list[Auction], int]:
        """List auctions with filters and pagination.

        Args:
            session: Database session
            page: Page number (1-indexed)
            limit: Items per page
            status: Filter by auction status
            auction_type: Filter by auction type
            city: Filter by city
            state: Filter by state
            min_price: Minimum price filter
            max_price: Maximum price filter
            sort_by: Sort field (prefix with - for descending)

        Returns:
            Tuple of (auctions list, total count)
        """
        query = session.query(Auction)

        # Apply filters
        if status:
            query = query.filter(Auction.status == status)
        if auction_type:
            query = query.filter(Auction.auction_type == auction_type)
        if city:
            query = query.filter(Auction.city.ilike(f"%{city}%"))
        if state:
            query = query.filter(Auction.state == state)

        # Price filters
        if min_price is not None:
            query = query.filter(Auction.price_start >= min_price)
        if max_price is not None:
            query = query.filter(Auction.price_start <= max_price)

        # Get total count
        total = query.count()

        # Sort
        if sort_by.startswith("-"):
            order_field = getattr(Auction, sort_by[1:])
            query = query.order_by(desc(order_field))
        else:
            order_field = getattr(Auction, sort_by)
            query = query.order_by(order_field)

        # Pagination
        offset = (page - 1) * limit
        auctions = query.offset(offset).limit(limit).all()

        return auctions, total

    @staticmethod
    def list_active_auctions(
        session: Session,
        days_ahead: int = 30,
    ) -> list[Auction]:
        """List auctions that are currently active or happening soon.

        Args:
            session: Database session
            days_ahead: Number of days to look ahead

        Returns:
            List of active/upcoming auctions
        """
        future_date = datetime.utcnow() + timedelta(days=days_ahead)

        return session.query(Auction).filter(
            or_(
                Auction.status == AuctionStatus.ACTIVE,
                and_(
                    Auction.status == AuctionStatus.SCHEDULED,
                    Auction.auction_date <= future_date,
                ),
            )
        ).order_by(Auction.auction_date).all()

    @staticmethod
    def create_auction(
        session: Session,
        auction_data: AuctionSchema,
    ) -> Auction:
        """Create new auction.

        Args:
            session: Database session
            auction_data: Auction schema data

        Returns:
            Created auction
        """
        auction = Auction(**auction_data.model_dump(exclude_unset=True))
        session.add(auction)
        session.commit()
        session.refresh(auction)
        return auction

    @staticmethod
    def update_auction(
        session: Session,
        auction_id: UUID,
        auction_data: dict,
    ) -> Optional[Auction]:
        """Update auction.

        Args:
            session: Database session
            auction_id: Auction ID
            auction_data: Data to update

        Returns:
            Updated auction or None
        """
        auction = session.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return None

        for key, value in auction_data.items():
            if hasattr(auction, key) and value is not None:
                setattr(auction, key, value)

        auction.updated_at = datetime.utcnow()
        session.commit()
        session.refresh(auction)
        return auction

    @staticmethod
    def delete_auction(session: Session, auction_id: UUID) -> bool:
        """Delete auction.

        Args:
            session: Database session
            auction_id: Auction ID

        Returns:
            True if deleted, False if not found
        """
        auction = session.query(Auction).filter(Auction.id == auction_id).first()
        if not auction:
            return False

        session.delete(auction)
        session.commit()
        return True

    @staticmethod
    def search_by_text(
        session: Session,
        query_text: str,
        limit: int = DEFAULT_LIMIT,
    ) -> list[Auction]:
        """Search auctions by text (title, description, address).

        Args:
            session: Database session
            query_text: Search text
            limit: Max results

        Returns:
            List of matching auctions
        """
        search_term = f"%{query_text}%"
        return session.query(Auction).filter(
            or_(
                Auction.title.ilike(search_term),
                Auction.description.ilike(search_term),
                Auction.address.ilike(search_term),
            )
        ).limit(limit).all()

    @staticmethod
    def get_by_source(
        session: Session,
        source_id: UUID,
    ) -> list[Auction]:
        """Get all auctions from a specific source.

        Args:
            session: Database session
            source_id: Source ID

        Returns:
            List of auctions
        """
        return session.query(Auction).filter(Auction.source_id == source_id).all()

    @staticmethod
    def count_by_status(session: Session) -> dict[str, int]:
        """Count auctions by status.

        Returns:
            Dict of status → count
        """
        results = session.query(
            Auction.status,
            func.count(Auction.id),
        ).group_by(Auction.status).all()

        return {status.value: count for status, count in results}

    @staticmethod
    def count_by_city(session: Session, limit: int = 10) -> list[tuple[str, int]]:
        """Get top cities by auction count.

        Returns:
            List of (city, count) tuples
        """
        from sqlalchemy import func

        results = session.query(
            Auction.city,
            func.count(Auction.id).label("count"),
        ).filter(
            Auction.city.isnot(None)
        ).group_by(
            Auction.city
        ).order_by(
            desc("count")
        ).limit(
            limit
        ).all()

        return results


# Import func for aggregations
from sqlalchemy import func
