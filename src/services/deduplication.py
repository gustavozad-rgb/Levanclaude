"""Deduplication service to detect duplicate auctions."""
from typing import Optional

from sqlalchemy.orm import Session

from src.models.database import Auction, DuplicateGroup
from src.utils.constants import (
    DEDUP_HIGH_CONFIDENCE,
    DEDUP_MEDIUM_CONFIDENCE,
    PRICE_TOLERANCE_PERCENT,
)
from src.utils.logger import logger


class DeduplicationService:
    """Detect and group duplicate auctions across sources."""

    def __init__(self, session: Session):
        """Initialize deduplication service.

        Args:
            session: Database session
        """
        self.session = session

    def check_duplicates(self, auction: Auction) -> Optional[DuplicateGroup]:
        """Check if auction is duplicate of existing ones.

        Returns dedup group if duplicates found, None otherwise.
        """
        # Level 1: Hash-based exact match (same source + external_id)
        # Already handled by unique constraint in database

        # Level 2: Fuzzy matching (address + price similarity)
        if auction.address and auction.price_start:
            duplicates = self._find_fuzzy_matches(auction)
            if duplicates:
                return self._create_duplicate_group(auction, duplicates)

        return None

    def _find_fuzzy_matches(self, auction: Auction) -> list[Auction]:
        """Find potential duplicates using fuzzy matching.

        Criteria:
        - Similar address
        - Similar price (within tolerance)
        - Same city
        """
        if not auction.address or not auction.price_start:
            return []

        # Query for candidates in same city with similar price
        candidates = self.session.query(Auction).filter(
            Auction.city == auction.city,
            Auction.id != auction.id,
            Auction.price_start.isnot(None),
        ).all()

        matches = []
        for candidate in candidates:
            score = self._calculate_similarity(auction, candidate)
            if score >= DEDUP_MEDIUM_CONFIDENCE:
                matches.append(candidate)
                logger.info(
                    f"🔗 Found potential duplicate: {auction.id} ≈ "
                    f"{candidate.id} (score: {score:.2f})"
                )

        return matches

    def _calculate_similarity(
        self,
        auction1: Auction,
        auction2: Auction,
    ) -> float:
        """Calculate similarity score between two auctions.

        Score from 0 (completely different) to 1 (identical).
        """
        score = 0.0

        # Address similarity (simple string matching)
        if auction1.address and auction2.address:
            similarity = self._string_similarity(
                auction1.address,
                auction2.address,
            )
            score += similarity * 0.4  # 40% weight

        # Price similarity
        if auction1.price_start and auction2.price_start:
            price_diff_percent = abs(
                auction1.price_start - auction2.price_start
            ) / max(auction1.price_start, auction2.price_start) * 100

            if price_diff_percent <= PRICE_TOLERANCE_PERCENT:
                price_score = 1.0 - (price_diff_percent / PRICE_TOLERANCE_PERCENT)
                score += price_score * 0.4  # 40% weight

        # City match
        if auction1.city and auction1.city == auction2.city:
            score += 0.2  # 20% weight

        return score

    @staticmethod
    def _string_similarity(str1: str, str2: str) -> float:
        """Calculate simple string similarity (0-1).

        Using Levenshtein-like approach.
        """
        if not str1 or not str2:
            return 0.0

        # Simple: common characters / total characters
        str1_lower = str1.lower()
        str2_lower = str2.lower()

        # Check if one contains the other (good for partial matches)
        if str1_lower in str2_lower or str2_lower in str1_lower:
            return 0.8

        # Count common words
        words1 = set(str1_lower.split())
        words2 = set(str2_lower.split())
        common = len(words1 & words2)
        total = len(words1 | words2)

        if total == 0:
            return 0.0

        return common / total

    def _create_duplicate_group(
        self,
        primary: Auction,
        related: list[Auction],
    ) -> DuplicateGroup:
        """Create or update duplicate group.

        Args:
            primary: Primary auction
            related: Related/duplicate auctions

        Returns:
            DuplicateGroup record
        """
        # Check if group already exists
        existing_group = self.session.query(DuplicateGroup).filter(
            DuplicateGroup.primary_auction_id == primary.id,
        ).first()

        if existing_group:
            # Update related auctions
            existing_group.related_auction_ids = [a.id for a in related]
            return existing_group

        # Create new group
        group = DuplicateGroup(
            primary_auction_id=primary.id,
            related_auction_ids=[a.id for a in related],
            confidence_score=DEDUP_HIGH_CONFIDENCE,
            dedup_method="fuzzy_match",
            manual_reviewed=0,
        )
        self.session.add(group)
        return group

    def deduplicate_all(self) -> dict[str, int]:
        """Run deduplication on all auctions.

        Returns:
            Statistics about deduplication
        """
        logger.info("🔍 Starting full deduplication scan")

        stats = {
            "total_auctions": 0,
            "duplicates_found": 0,
            "groups_created": 0,
        }

        # Get all auctions
        auctions = self.session.query(Auction).all()
        stats["total_auctions"] = len(auctions)

        # Check each auction
        for auction in auctions:
            existing_group = self.session.query(DuplicateGroup).filter(
                DuplicateGroup.primary_auction_id == auction.id,
            ).first()

            if not existing_group:
                group = self.check_duplicates(auction)
                if group:
                    self.session.add(group)
                    stats["duplicates_found"] += len(group.related_auction_ids)
                    stats["groups_created"] += 1

        self.session.commit()
        logger.info(
            f"✅ Deduplication complete: {stats['duplicates_found']} "
            f"duplicates in {stats['groups_created']} groups"
        )

        return stats
