# Real Estate Auction Scraper - Codebase Documentation

## Project Overview

A comprehensive web scraper and management system for real estate auction opportunities from multiple sources:
- Leiloeiros privados (private auctioneers)
- Bancos (Caixa, Itaú, Bradesco, etc)
- Credores (creditors)
- Órgãos judiciais (judicial bodies)

Supports both judicial and extrajudicial auctions.

## Tech Stack

- **Backend**: Python 3.11 + FastAPI
- **Database**: PostgreSQL 15 (with JSONB for flexible data)
- **Cache/Queue**: Redis 7
- **Search**: Elasticsearch 8
- **Task Queue**: Celery with Redis broker
- **Scheduling**: APScheduler
- **Containerization**: Docker + Docker Compose

## Project Structure

```
src/
├── app/
│   ├── main.py              # FastAPI application factory
│   ├── config.py            # Configuration management
│   └── dependencies.py      # Dependency injection (to be created)
├── api/
│   └── v1/
│       ├── auctions.py      # Auction endpoints (to be created)
│       ├── search.py        # Search endpoints (to be created)
│       ├── scraping.py      # Scraper control endpoints (to be created)
│       └── websocket.py     # WebSocket handlers (to be created)
├── models/
│   ├── enums.py             # Status/type enumerations
│   ├── database.py          # SQLAlchemy ORM models
│   └── schemas.py           # Pydantic validation schemas
├── db/
│   ├── base.py              # Database base config (to be created)
│   ├── session.py           # Session management (to be created)
│   └── crud/
│       ├── auction.py       # CRUD for auctions (to be created)
│       └── scraper_run.py   # CRUD for scraper runs (to be created)
├── scrapers/
│   ├── base.py              # BaseScraper abstract class (to be created)
│   ├── adapters/
│   │   ├── leiloeiro_adapter.py    # Generic auctioneer adapter (to be created)
│   │   ├── banco_adapter.py        # Bank auction adapter (to be created)
│   │   └── judicial_adapter.py     # Judicial auction adapter (to be created)
│   ├── parsers/
│   │   ├── html_parser.py          # HTML parsing utilities (to be created)
│   │   └── data_normalizer.py      # Data standardization (to be created)
│   └── tasks.py             # Celery scraper tasks (to be created)
├── services/
│   ├── deduplication.py     # Duplicate detection (to be created)
│   ├── update_detection.py  # Change tracking (to be created)
│   └── notification.py      # Alert notifications (to be created)
├── utils/
│   ├── validators.py        # Custom validation functions (to be created)
│   ├── formatters.py        # Data formatting utilities (to be created)
│   ├── logger.py            # Logging configuration (to be created)
│   └── constants.py         # Application constants (to be created)
└── celery_app.py            # Celery configuration

tests/                        # Test suite (to be created)
config/                       # Configuration files
├── sources.yaml             # Scraper sources configuration
└── logging.yaml             # Logging configuration
docker/                       # Docker configuration
├── Dockerfile
└── docker-compose.yml
scripts/                      # Utility scripts
├── init_db.py               # Database initialization (to be created)
└── seed_sources.py          # Load scraper sources (to be created)
```

## Database Schema

### Core Tables

**auctions** - Main auction records
- `id` (UUID): Primary key
- `source_id` (FK): Source this auction was scraped from
- `external_id` (String): ID from original source
- `title`, `description`: Auction details
- `status` (Enum): scheduled, active, paused, finished, cancelled
- `auction_type` (Enum): judicial, extrajudicial, etc
- `price_*`: Various price fields (min, start, current, reserve)
- `address`, `city`, `state`, `zipcode`: Location
- `auction_date`, `end_date`: Timing
- `extra_data` (JSONB): Flexible data per source
- Timestamps: created_at, updated_at, scraped_at

**properties** - Property-specific details (related to auctions)
- Area, bedrooms, bathrooms, garage spaces
- Year built, condition
- Extra data in JSONB

**scraped_sources** - Scraper configuration
- Name, URL, type (leiloeiro, banco, etc)
- Adapter type (which scraper to use)
- Configuration for that source
- Last scraped timestamp

**scraper_runs** - Execution log
- Status, timestamps, duration
- Statistics (items found, added, updated, errors)

**auction_versions** - Change history
- Track which fields changed in each update
- Preserve old vs new values

**duplicate_groups** - Deduplication results
- Links suspected duplicates across sources
- Confidence scores
- Manual review status

## Key Features to Implement

### Phase 1: Core Scraping
- [ ] BaseScraper abstract class
- [ ] LeiloeiroAdapter for generic auctioneer sites
- [ ] BancoAdapter for bank auctions
- [ ] Data normalization and validation
- [ ] Duplicate detection (hash-based)
- [ ] Change tracking

### Phase 2: API
- [ ] CRUD endpoints for auctions
- [ ] Search with filters (city, price, type, status)
- [ ] Pagination and sorting
- [ ] WebSocket for real-time updates
- [ ] Watchlist functionality
- [ ] Alert rules engine

### Phase 3: Advanced Features
- [ ] Fuzzy matching deduplication
- [ ] Elasticsearch integration
- [ ] Geolocation queries
- [ ] Price analytics
- [ ] Admin dashboard
- [ ] Monitoring/metrics

## Configuration

### Environment Variables
See `.env.example` for all available settings.

### Scraper Sources
Configure sources in `config/sources.yaml`:
- URL patterns
- CSS selectors for parsing
- Adapter type
- Scrape intervals

## Running the Application

### Development with Docker Compose
```bash
# Start all services (PostgreSQL, Redis, Elasticsearch, FastAPI)
docker-compose up -d

# Apply database migrations
# (Alembic setup needed)

# Access API docs at http://localhost:8000/docs
```

### Local Development (without Docker)
```bash
# Install dependencies
poetry install

# Set up environment
cp .env.example .env
# Edit .env with local database/redis URLs

# Run FastAPI
uvicorn src.app.main:app --reload

# In another terminal, run Celery
celery -A src.celery_app worker --loglevel=info
```

## Testing
```bash
pytest tests/
pytest --cov=src tests/  # With coverage
```

## Next Steps

1. Complete **Phase 0** (structure + Docker setup) ✓
2. Implement **Phase 1**: Core scrapers and data models
3. Build **Phase 2**: REST API endpoints
4. Add **Phase 3**: Advanced features and integrations
5. Deploy and monitor in production

## Notes for Future Development

- All source-specific logic should be in adapters under `src/scrapers/adapters/`
- Use `extra_data` JSONB column for data that varies by source
- Always validate and normalize data in parsers before storing
- Implement comprehensive logging for scraper debugging
- Plan for rate limiting per source to avoid being blocked
- Consider proxy rotation for robustness
- Implement circuit breaker pattern for flaky sources
