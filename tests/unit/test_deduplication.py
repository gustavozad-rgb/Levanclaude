"""Tests for deduplication service."""
import pytest
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.db.base import Base
from src.models.database import Auction, ScrapedSource
from src.models.enums import AuctionStatus, AuctionType
from src.services.deduplication import DeduplicationService


@pytest.fixture
def db_session():
    """Create in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def source(db_session):
    """Create a test source."""
    source = ScrapedSource(
        id=uuid4(),
        name="Test Source",
        url="https://example.com",
        source_type="test",
        adapter_type="LeiloeiroAdapter",
    )
    db_session.add(source)
    db_session.commit()
    return source


def create_auction(
    db_session,
    source_id,
    external_id,
    title,
    price_start=None,
    address=None,
    city=None,
):
    """Helper to create test auction."""
    auction = Auction(
        id=uuid4(),
        source_id=source_id,
        external_id=external_id,
        title=title,
        status=AuctionStatus.ACTIVE,
        auction_type=AuctionType.EXTRAJUDICIAL,
        price_start=price_start,
        address=address,
        city=city,
    )
    db_session.add(auction)
    db_session.commit()
    return auction


class TestStringSimilarity:
    """Test string similarity calculation."""

    def test_string_similarity_identical(self):
        """Test identical strings."""
        score = DeduplicationService._string_similarity(
            "Rua A, 123",
            "Rua A, 123",
        )
        assert score == 0.8  # Contains check

    def test_string_similarity_partial(self):
        """Test partial match."""
        score = DeduplicationService._string_similarity(
            "Rua A, 123, São Paulo",
            "Rua A, 123",
        )
        assert score > 0.5  # Common words

    def test_string_similarity_different(self):
        """Test different strings."""
        score = DeduplicationService._string_similarity(
            "Rua A",
            "Rua B",
        )
        assert score < 0.5

    def test_string_similarity_empty(self):
        """Test empty strings."""
        score = DeduplicationService._string_similarity("", "text")
        assert score == 0.0


class TestSimilarityCalculation:
    """Test auction similarity calculation."""

    def test_similarity_identical_auction(self, db_session, source):
        """Test similarity of identical auctions."""
        auction1 = create_auction(
            db_session,
            source.id,
            "ext1",
            "Casa em SP",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )
        auction2 = create_auction(
            db_session,
            source.id,
            "ext2",
            "Casa em SP",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )

        dedup = DeduplicationService(db_session)
        score = dedup._calculate_similarity(auction1, auction2)
        assert score > 0.8  # Should be very similar

    def test_similarity_different_city(self, db_session, source):
        """Test that different cities reduce similarity."""
        auction1 = create_auction(
            db_session,
            source.id,
            "ext1",
            "Casa",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )
        auction2 = create_auction(
            db_session,
            source.id,
            "ext2",
            "Casa",
            price_start=100000.0,
            address="Rua A, 123",
            city="Rio de Janeiro",
        )

        dedup = DeduplicationService(db_session)
        score = dedup._calculate_similarity(auction1, auction2)
        assert score < 0.7  # Different city should reduce score

    def test_similarity_price_tolerance(self, db_session, source):
        """Test price tolerance (5% by default)."""
        auction1 = create_auction(
            db_session,
            source.id,
            "ext1",
            "Casa",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )

        # Price within 5% tolerance
        auction2 = create_auction(
            db_session,
            source.id,
            "ext2",
            "Casa",
            price_start=102000.0,  # 2% higher
            address="Rua A, 123",
            city="São Paulo",
        )

        dedup = DeduplicationService(db_session)
        score = dedup._calculate_similarity(auction1, auction2)
        assert score > 0.7  # Should still match

    def test_similarity_price_outside_tolerance(self, db_session, source):
        """Test price outside tolerance."""
        auction1 = create_auction(
            db_session,
            source.id,
            "ext1",
            "Casa",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )

        # Price outside 5% tolerance
        auction2 = create_auction(
            db_session,
            source.id,
            "ext2",
            "Casa",
            price_start=110000.0,  # 10% higher
            address="Rua A, 123",
            city="São Paulo",
        )

        dedup = DeduplicationService(db_session)
        score = dedup._calculate_similarity(auction1, auction2)
        # Price difference no longer contributes, but address does
        assert score > 0.4


class TestDuplicateDetection:
    """Test duplicate detection."""

    def test_find_fuzzy_matches(self, db_session, source):
        """Test finding fuzzy matches."""
        auction1 = create_auction(
            db_session,
            source.id,
            "ext1",
            "Casa em SP",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )

        # Similar auction
        create_auction(
            db_session,
            source.id,
            "ext2",
            "Casa em SP",
            price_start=101000.0,
            address="Rua A, 123",
            city="São Paulo",
        )

        dedup = DeduplicationService(db_session)
        matches = dedup._find_fuzzy_matches(auction1)
        assert len(matches) > 0

    def test_no_matches_different_city(self, db_session, source):
        """Test no matches in different city."""
        auction1 = create_auction(
            db_session,
            source.id,
            "ext1",
            "Casa",
            price_start=100000.0,
            address="Rua A, 123",
            city="São Paulo",
        )

        create_auction(
            db_session,
            source.id,
            "ext2",
            "Casa",
            price_start=100000.0,
            address="Rua A, 123",
            city="Rio de Janeiro",
        )

        dedup = DeduplicationService(db_session)
        matches = dedup._find_fuzzy_matches(auction1)
        assert len(matches) == 0  # Different city
