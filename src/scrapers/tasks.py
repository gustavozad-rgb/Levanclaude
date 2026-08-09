"""Celery tasks for scraping."""
from datetime import datetime
from uuid import UUID

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.app.config import get_settings
from src.celery_app import celery_app
from src.db.base import Base
from src.models.database import ScraperRun, ScrapedSource
from src.models.enums import ScraperRunStatus
from src.scrapers.adapters.leiloeiro_adapter import LeiloeiroAdapter
from src.services.deduplication import DeduplicationService
from src.utils.logger import logger

settings = get_settings()

# Create database engine for tasks (lazy loading)
_engine = None
_SessionLocal = None


def get_db_engine():
    """Get or create database engine for tasks."""
    global _engine
    if _engine is None:
        _engine = create_engine(settings.database_url)
    return _engine


def get_session_local():
    """Get or create session factory for tasks."""
    global _SessionLocal
    if _SessionLocal is None:
        engine = get_db_engine()
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _SessionLocal


@celery_app.task(bind=True, name="scraper.scrape_source")
def scrape_source(self, source_id: str) -> dict:
    """Scrape a single source.

    Args:
        source_id: Source identifier

    Returns:
        Scraping statistics
    """
    SessionLocal = get_session_local()
    session = SessionLocal()
    scraper_run = None

    try:
        logger.info(f"📌 Task {self.request.id}: Scraping {source_id}")

        # Get source configuration
        source = session.query(ScrapedSource).filter_by(id=source_id).first()
        if not source:
            logger.error(f"❌ Source {source_id} not found")
            return {"error": "Source not found"}

        if not source.enabled:
            logger.info(f"⏭️ Source {source_id} is disabled")
            return {"skipped": True}

        # Create scraper run record
        scraper_run = ScraperRun(
            source_id=source_id,
            status=ScraperRunStatus.RUNNING,
        )
        session.add(scraper_run)
        session.commit()

        # Get appropriate adapter
        adapter_class = _get_adapter_class(source.adapter_type)
        if not adapter_class:
            raise ValueError(f"Unknown adapter type: {source.adapter_type}")

        # Run scraper
        adapter = adapter_class(
            source_id=str(source_id),
            base_url=source.url,
            config=source.config or {},
            session=session,
        )

        scrape_stats = adapter.scrape()

        # Update scraper run
        scraper_run.status = ScraperRunStatus.SUCCESS
        scraper_run.items_found = scrape_stats.get("items_found", 0)
        scraper_run.items_added = scrape_stats.get("items_added", 0)
        scraper_run.items_updated = scrape_stats.get("items_updated", 0)
        scraper_run.items_errors = scrape_stats.get("items_errors", 0)
        scraper_run.finished_at = datetime.utcnow()

        if "started_at" in scrape_stats and scrape_stats.get("finished_at"):
            duration = (
                scrape_stats["finished_at"] - scrape_stats["started_at"]
            ).total_seconds()
            scraper_run.duration_seconds = duration

        # Update source last scraped time
        source.last_scraped_at = datetime.utcnow()

        session.commit()

        logger.info(f"✅ Scrape successful for {source_id}")
        return {
            "source_id": str(source_id),
            "status": "success",
            **scrape_stats,
        }

    except Exception as e:
        logger.error(f"❌ Error scraping {source_id}: {e}")

        if scraper_run:
            scraper_run.status = ScraperRunStatus.FAILED
            scraper_run.error_message = str(e)
            scraper_run.finished_at = datetime.utcnow()

        session.commit()

        return {
            "source_id": str(source_id),
            "status": "failed",
            "error": str(e),
        }

    finally:
        session.close()


@celery_app.task(bind=True, name="scraper.scrape_all_sources")
def scrape_all_sources(self) -> dict:
    """Scrape all enabled sources.

    Returns:
        Combined statistics
    """
    logger.info(f"🚀 Starting full scrape job (task {self.request.id})")

    session = SessionLocal()

    try:
        # Get all enabled sources
        sources = session.query(ScrapedSource).filter_by(enabled=True).all()
        logger.info(f"Found {len(sources)} enabled sources")

        results = []
        for source in sources:
            result = scrape_source.delay(str(source.id))
            results.append(result)

        return {
            "total_sources": len(sources),
            "task_ids": [r.id for r in results],
        }

    except Exception as e:
        logger.error(f"❌ Error in scrape_all_sources: {e}")
        return {"error": str(e)}

    finally:
        session.close()


@celery_app.task(bind=True, name="scraper.deduplicate_auctions")
def deduplicate_auctions(self) -> dict:
    """Run deduplication on all auctions.

    Returns:
        Deduplication statistics
    """
    logger.info(f"🔍 Starting deduplication task (task {self.request.id})")

    session = SessionLocal()

    try:
        dedup_service = DeduplicationService(session)
        stats = dedup_service.deduplicate_all()

        return {
            "status": "success",
            **stats,
        }

    except Exception as e:
        logger.error(f"❌ Error in deduplication: {e}")
        return {"status": "failed", "error": str(e)}

    finally:
        session.close()


def _get_adapter_class(adapter_type: str):
    """Get adapter class by type name.

    Args:
        adapter_type: Adapter type string

    Returns:
        Adapter class or None
    """
    adapters = {
        "LeiloeiroAdapter": LeiloeiroAdapter,
        "BancoAdapter": LeiloeiroAdapter,  # Use leiloeiro as fallback
        "JudicialAdapter": LeiloeiroAdapter,  # Use leiloeiro as fallback
    }

    return adapters.get(adapter_type)


# Optional: Schedule periodic tasks
@celery_app.task
def setup_periodic_tasks():
    """Set up periodic tasks (call once on startup)."""
    from celery.schedules import crontab

    # Scrape all sources daily at 6 AM
    celery_app.add_periodic_task(
        crontab(hour=6, minute=0),
        scrape_all_sources.s(),
        name="Daily full scrape",
    )

    # Deduplicate daily at 7 AM
    celery_app.add_periodic_task(
        crontab(hour=7, minute=0),
        deduplicate_auctions.s(),
        name="Daily deduplication",
    )
