"""Example: How to use the scraper system."""
from datetime import datetime
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.db.base import Base
from src.db.crud.auction import AuctionCRUD
from src.models.database import Auction, ScrapedSource
from src.models.enums import AuctionStatus, AuctionType, PropertyType
from src.models.schemas import AuctionSchema
from src.scrapers.parsers.data_normalizer import DataNormalizer
from src.services.deduplication import DeduplicationService

# Setup database (using SQLite for example)
engine = create_engine("sqlite:///auction_scraper_example.db", echo=True)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()


def example_data_normalization():
    """Example 1: Data Normalization"""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Data Normalization")
    print("=" * 60)

    normalizer = DataNormalizer()

    # Normalize price
    price = "R$ 150.000,00"
    normalized_price = normalizer.normalize_price(price)
    print(f"\n📊 Price Normalization:")
    print(f"   Input:  {price}")
    print(f"   Output: R$ {normalized_price:,.2f}")

    # Normalize address
    address = "Rua das Flores, 123, São Paulo, SP 01310-100"
    normalized_addr = normalizer.normalize_address(address)
    print(f"\n📍 Address Normalization:")
    print(f"   Input:  {address}")
    print(f"   Output:")
    print(f"      - Address: {normalized_addr['address']}")
    print(f"      - City:    {normalized_addr['city']}")
    print(f"      - State:   {normalized_addr['state']}")
    print(f"      - Zipcode: {normalized_addr['zipcode']}")

    # Normalize date
    date_str = "15 de julho de 2024"
    normalized_date = normalizer.normalize_date(date_str)
    print(f"\n📅 Date Normalization:")
    print(f"   Input:  {date_str}")
    print(f"   Output: {normalized_date.strftime('%Y-%m-%d')}")

    # Normalize status
    status = "em andamento"
    normalized_status = normalizer.normalize_status(status)
    print(f"\n⚡ Status Normalization:")
    print(f"   Input:  {status}")
    print(f"   Output: {normalized_status.value}")

    # Extract area
    text_with_area = "Lindíssima casa com 120m² de área"
    area = normalizer.extract_area_m2(text_with_area)
    print(f"\n📐 Area Extraction:")
    print(f"   Input:  {text_with_area}")
    print(f"   Output: {area} m²")


def example_create_source():
    """Example 2: Create Scraper Source"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Create Scraper Source Configuration")
    print("=" * 60)

    source = ScrapedSource(
        id=uuid4(),
        name="Leiloeiro ABC - São Paulo",
        url="https://example-leiloeiro-abc.com.br",
        source_type="leiloeiro",
        priority=1,
        enabled=True,
        adapter_type="LeiloeiroAdapter",
        config={
            "list_page": "/auctions",
            "selectors": {
                "list_container": "div.auction-card",
                "title": "h3.auction-title",
                "price": "span.price-value",
                "date": "span.auction-date",
                "location": "span.location-text",
                "status": "span.auction-status",
            },
        },
    )

    session.add(source)
    session.commit()

    print(f"\n✅ Source Created:")
    print(f"   ID:     {source.id}")
    print(f"   Name:   {source.name}")
    print(f"   URL:    {source.url}")
    print(f"   Type:   {source.source_type}")
    print(f"   Status: {'Enabled' if source.enabled else 'Disabled'}")

    return source


def example_create_auctions(source):
    """Example 3: Create Auction Records"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Create Auction Records")
    print("=" * 60)

    auctions_data = [
        {
            "external_id": "auction-001",
            "title": "Apartamento 2 Quartos - Consolação",
            "price_start": 180000.0,
            "price_current": 195000.0,
            "status": AuctionStatus.ACTIVE,
            "auction_type": AuctionType.EXTRAJUDICIAL,
            "address": "Rua Augusta, 1234",
            "city": "São Paulo",
            "state": "SP",
            "auction_date": datetime(2024, 7, 15),
            "property_type": PropertyType.RESIDENTIAL,
        },
        {
            "external_id": "auction-002",
            "title": "Casa 3 Quartos - Tatuapé",
            "price_start": 220000.0,
            "price_current": 220000.0,
            "status": AuctionStatus.ACTIVE,
            "auction_type": AuctionType.EXTRAJUDICIAL,
            "address": "Rua Tabapuã, 5678",
            "city": "São Paulo",
            "state": "SP",
            "auction_date": datetime(2024, 7, 18),
            "property_type": PropertyType.RESIDENTIAL,
        },
        {
            "external_id": "auction-003",
            "title": "Sobrado 4 Quartos - Jaguaré",
            "price_start": 150000.0,
            "price_current": 168000.0,
            "status": AuctionStatus.ACTIVE,
            "auction_type": AuctionType.JUDICIAL,
            "address": "Rua das Acácias, 999",
            "city": "São Paulo",
            "state": "SP",
            "auction_date": datetime(2024, 7, 20),
            "property_type": PropertyType.RESIDENTIAL,
        },
    ]

    created_auctions = []
    for idx, data in enumerate(auctions_data, 1):
        auction = Auction(
            id=uuid4(),
            source_id=source.id,
            **data,
        )
        session.add(auction)
        created_auctions.append(auction)
        print(f"\n✅ Auction {idx} Created:")
        print(f"   Title:   {data['title']}")
        print(f"   Price:   R$ {data['price_start']:,.2f} → R$ {data['price_current']:,.2f}")
        print(f"   Location: {data['city']}, {data['state']}")
        print(f"   Date:    {data['auction_date'].strftime('%d/%m/%Y')}")

    session.commit()
    return created_auctions


def example_search_auctions():
    """Example 4: Search Auctions"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Search Auctions with Filters")
    print("=" * 60)

    # Search 1: All active auctions in São Paulo up to R$ 200k
    auctions, total = AuctionCRUD.list_auctions(
        session=session,
        status=AuctionStatus.ACTIVE,
        city="São Paulo",
        max_price=200000.0,
        limit=10,
    )

    print(f"\n🔍 Search 1: Active auctions in SP, up to R$ 200k")
    print(f"   Found: {total} results")
    for auction in auctions:
        print(f"   - {auction.title}: R$ {auction.price_current:,.2f}")

    # Search 2: All auctions by text search
    results = AuctionCRUD.search_by_text(session, "casa", limit=5)
    print(f"\n🔍 Search 2: Text search for 'casa'")
    print(f"   Found: {len(results)} results")
    for auction in results:
        print(f"   - {auction.title}")

    # Search 3: Statistics
    by_city = AuctionCRUD.count_by_city(session, limit=5)
    print(f"\n📊 Search 3: Auctions by City (Top 5)")
    for city, count in by_city:
        print(f"   - {city}: {count} auctions")


def example_deduplication(auctions):
    """Example 5: Deduplication"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Duplicate Detection")
    print("=" * 60)

    # Create a duplicate (simulating scrape from another source)
    source2 = ScrapedSource(
        id=uuid4(),
        name="Leiloeiro XYZ",
        url="https://example-leiloeiro-xyz.com.br",
        source_type="leiloeiro",
        adapter_type="LeiloeiroAdapter",
    )
    session.add(source2)
    session.commit()

    # Add a duplicate with slightly different data
    duplicate = Auction(
        id=uuid4(),
        source_id=source2.id,
        external_id="xyz-001",
        title="Apartamento - Consolação (similar)",
        price_start=182000.0,  # Within 5% tolerance
        price_current=194000.0,
        status=AuctionStatus.ACTIVE,
        auction_type=AuctionType.EXTRAJUDICIAL,
        address="Rua Augusta, 1230",  # Similar address
        city="São Paulo",
        state="SP",
        auction_date=datetime(2024, 7, 15),
        property_type=PropertyType.RESIDENTIAL,
    )
    session.add(duplicate)
    session.commit()

    print(f"\n🔗 Original Auction:")
    print(f"   Title:   {auctions[0].title}")
    print(f"   Price:   R$ {auctions[0].price_start:,.2f}")
    print(f"   Address: {auctions[0].address}")

    print(f"\n🔗 Potential Duplicate:")
    print(f"   Title:   {duplicate.title}")
    print(f"   Price:   R$ {duplicate.price_start:,.2f} ({100*abs(duplicate.price_start-auctions[0].price_start)/auctions[0].price_start:.1f}% difference)")
    print(f"   Address: {duplicate.address}")

    # Run deduplication
    dedup_service = DeduplicationService(session)
    group = dedup_service.check_duplicates(auctions[0])

    if group:
        print(f"\n✅ Duplicates Detected!")
        print(f"   Group ID: {group.id}")
        print(f"   Primary:  {auctions[0].id}")
        print(f"   Related:  {group.related_auction_ids}")
        print(f"   Confidence: {group.confidence_score:.2%}")
    else:
        print(f"\n❌ No duplicates found (but check manual review)")


def example_celery_tasks():
    """Example 6: Celery Tasks (for reference)"""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Celery Tasks (Background Jobs)")
    print("=" * 60)

    print("""
Available Celery tasks:

1. scrape_source(source_id)
   - Scrape a single source
   - Usage: celery -A src.celery_app call scraper.scrape_source --args='["source-id"]'

2. scrape_all_sources()
   - Scrape all enabled sources in parallel
   - Usage: celery -A src.celery_app call scraper.scrape_all_sources

3. deduplicate_auctions()
   - Run full deduplication pass
   - Usage: celery -A src.celery_app call scraper.deduplicate_auctions

SCHEDULED TASKS:
- Daily 6 AM: scrape_all_sources()
- Daily 7 AM: deduplicate_auctions()

To start Celery worker:
  celery -A src.celery_app worker --loglevel=info

To monitor tasks:
  celery -A src.celery_app events
    """)


def main():
    """Run all examples."""
    print("\n" + "╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "Real Estate Auction Scraper - Examples" + " " * 10 + "║")
    print("╚" + "=" * 58 + "╝")

    try:
        # Run examples in order
        example_data_normalization()

        source = example_create_source()
        auctions = example_create_auctions(source)
        example_search_auctions()
        example_deduplication(auctions)
        example_celery_tasks()

        print("\n" + "=" * 60)
        print("✅ All examples completed successfully!")
        print("=" * 60)
        print("\n📚 Next Steps:")
        print("   1. Run tests: pytest tests/")
        print("   2. Start API: uvicorn src.app.main:app --reload")
        print("   3. Start Celery: celery -A src.celery_app worker")
        print("   4. Check database: sqlite3 auction_scraper_example.db")
        print()

    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()
