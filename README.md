# Real Estate Auction Scraper

A comprehensive tool to scrape and manage real estate auction opportunities from Brazilian sources including private auctioneers, banks, creditors, and judicial bodies.

## Features

- 🏠 Scrapes judicial and extrajudicial auctions
- 🔍 Full-text search with advanced filtering
- 📊 Real-time alerts and watchlist
- 🔄 Automatic deduplication across sources
- 📈 Price history and analytics
- 🚀 Scalable architecture with Celery workers

## Quick Start

### Prerequisites
- Python 3.11+
- Docker and Docker Compose (recommended)
- PostgreSQL 15
- Redis 7
- Elasticsearch 8

### Development Setup

```bash
# Clone repository
git clone <repo>
cd Levanclaude

# Copy environment file
cp .env.example .env

# Start services
docker-compose up -d

# Install dependencies
poetry install

# Run FastAPI
poetry run uvicorn src.app.main:app --reload
```

Access the API at `http://localhost:8000/docs`

## Project Structure

See [CLAUDE.md](./CLAUDE.md) for detailed documentation about:
- Architecture and design decisions
- Database schema
- Implementation phases
- Configuration

## API Endpoints (To Be Implemented)

- `GET /api/v1/auctions` - List auctions with filters
- `GET /api/v1/auctions/{id}` - Get auction details
- `POST /api/v1/search` - Full-text search
- `POST /api/v1/watchlist` - Manage watchlist
- `GET /api/v1/scraping/status` - Scraper status
- `WS /ws/updates` - Real-time updates

## Development

### Testing
```bash
pytest tests/
```

### Code Quality
```bash
black src/
flake8 src/
mypy src/
```

### Running Celery Worker
```bash
celery -A src.celery_app worker --loglevel=info
```

## Architecture

The system consists of:

1. **Scraper Module** - Extracts data from various sources
2. **API Server** - REST/WebSocket endpoints for access
3. **Background Jobs** - Celery tasks for async scraping
4. **Database** - PostgreSQL with JSONB for flexibility
5. **Search** - Elasticsearch for full-text queries
6. **Cache** - Redis for performance

See [CLAUDE.md](./CLAUDE.md) for detailed architecture diagrams.

## Implementation Phases

- **Phase 0** ✓ Base structure and Docker setup
- **Phase 1** - Core scraping and data models
- **Phase 2** - REST API endpoints
- **Phase 3** - Advanced features (search, analytics, dashboard)

## License

MIT

## Contributing

See [CLAUDE.md](./CLAUDE.md) for development guidelines.
