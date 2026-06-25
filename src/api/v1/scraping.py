"""Scraper control and monitoring API endpoints."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from src.app.dependencies import get_db
from src.models.database import ScrapedSource, ScraperRun
from src.models.schemas import ScraperRunSchema, ScraperSourceSchema
from src.models.enums import ScraperRunStatus
from src.scrapers.tasks import scrape_source, scrape_all_sources, deduplicate_auctions
from src.utils.logger import logger

router = APIRouter(prefix="/scraping", tags=["scraping"])


@router.get("/sources", response_model=list[ScraperSourceSchema])
async def list_sources(
    db: Session = Depends(get_db),
):
    """Get list of all configured scraper sources.

    Returns:
    - List of scraper source configurations
    """
    sources = db.query(ScrapedSource).all()
    return [ScraperSourceSchema.from_orm(s) for s in sources]


@router.get("/sources/{source_id}", response_model=ScraperSourceSchema)
async def get_source(
    source_id: UUID,
    db: Session = Depends(get_db),
):
    """Get details of a specific scraper source.

    Args:
    - source_id: UUID of the scraper source

    Returns:
    - Scraper source configuration
    """
    source = db.query(ScrapedSource).filter_by(id=source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    return ScraperSourceSchema.from_orm(source)


@router.get("/status", response_model=dict)
async def scraper_status(
    db: Session = Depends(get_db),
):
    """Get current scraper status and statistics.

    Returns:
    - Online/offline status for each source
    - Last scrape timestamp
    - Recent run statistics
    """
    sources = db.query(ScrapedSource).all()

    status_data = []
    for source in sources:
        last_run = db.query(ScraperRun).filter_by(
            source_id=source.id,
        ).order_by(ScraperRun.started_at.desc()).first()

        status_data.append({
            "id": str(source.id),
            "name": source.name,
            "enabled": bool(source.enabled),
            "last_scraped": source.last_scraped_at.isoformat() if source.last_scraped_at else None,
            "last_run": {
                "status": last_run.status.value,
                "started": last_run.started_at.isoformat(),
                "finished": last_run.finished_at.isoformat() if last_run.finished_at else None,
                "items_found": last_run.items_found,
                "items_added": last_run.items_added,
                "items_updated": last_run.items_updated,
                "items_errors": last_run.items_errors,
            } if last_run else None,
        })

    return {
        "total_sources": len(sources),
        "enabled_sources": sum(1 for s in sources if s.enabled),
        "sources": status_data,
    }


@router.post("/trigger/source/{source_id}", response_model=dict)
async def trigger_source_scrape(
    source_id: UUID,
    db: Session = Depends(get_db),
):
    """Manually trigger scraping for a specific source.

    Args:
    - source_id: UUID of the source to scrape

    Returns:
    - Task ID and status
    """
    source = db.query(ScrapedSource).filter_by(id=source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")

    # Enqueue task
    task = scrape_source.delay(str(source_id))

    logger.info(f"📌 Triggered scrape for {source.name} (task: {task.id})")

    return {
        "status": "queued",
        "task_id": task.id,
        "source_id": str(source_id),
        "source_name": source.name,
    }


@router.post("/trigger/all", response_model=dict)
async def trigger_all_scrape():
    """Manually trigger scraping for all enabled sources.

    Returns:
    - Parent task ID that manages all source scrapes
    """
    # Enqueue task
    task = scrape_all_sources.delay()

    logger.info(f"🚀 Triggered full scrape of all sources (task: {task.id})")

    return {
        "status": "queued",
        "task_id": task.id,
        "message": "All enabled sources have been queued for scraping",
    }


@router.post("/deduplicate", response_model=dict)
async def trigger_deduplication():
    """Manually trigger deduplication process.

    Scans all auctions and detects/groups duplicates across sources.

    Returns:
    - Task ID and status
    """
    task = deduplicate_auctions.delay()

    logger.info(f"🔍 Triggered deduplication (task: {task.id})")

    return {
        "status": "queued",
        "task_id": task.id,
        "message": "Deduplication process has been queued",
    }


@router.get("/runs", response_model=list[ScraperRunSchema])
async def list_scraper_runs(
    source_id: Optional[UUID] = Query(None),
    status: Optional[ScraperRunStatus] = Query(None),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Get list of scraper runs (execution history).

    Query Parameters:
    - source_id: Filter by source (optional)
    - status: Filter by run status (optional)
    - limit: Maximum results to return

    Returns:
    - List of recent scraper runs
    """
    query = db.query(ScraperRun)

    if source_id:
        query = query.filter(ScraperRun.source_id == source_id)

    if status:
        query = query.filter(ScraperRun.status == status)

    runs = query.order_by(
        ScraperRun.started_at.desc()
    ).limit(limit).all()

    return [ScraperRunSchema.from_orm(r) for r in runs]


@router.get("/runs/{run_id}", response_model=ScraperRunSchema)
async def get_scraper_run(
    run_id: UUID,
    db: Session = Depends(get_db),
):
    """Get details of a specific scraper run.

    Args:
    - run_id: UUID of the scraper run

    Returns:
    - Detailed scraper run information
    """
    run = db.query(ScraperRun).filter_by(id=run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Scraper run not found")

    return ScraperRunSchema.from_orm(run)


@router.get("/runs/source/{source_id}", response_model=list[ScraperRunSchema])
async def get_source_runs(
    source_id: UUID,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get all runs for a specific source.

    Args:
    - source_id: UUID of the scraper source

    Returns:
    - List of runs for that source
    """
    runs = db.query(ScraperRun).filter(
        ScraperRun.source_id == source_id,
    ).order_by(
        ScraperRun.started_at.desc(),
    ).limit(limit).all()

    return [ScraperRunSchema.from_orm(r) for r in runs]


@router.get("/stats", response_model=dict)
async def scraper_stats(
    db: Session = Depends(get_db),
):
    """Get overall scraper statistics.

    Returns:
    - Total items scraped
    - Success/failure rates
    - Average items per run
    """
    runs = db.query(ScraperRun).all()

    if not runs:
        return {
            "total_runs": 0,
            "successful_runs": 0,
            "failed_runs": 0,
            "total_items_found": 0,
            "total_items_added": 0,
        }

    successful = sum(1 for r in runs if r.status == ScraperRunStatus.SUCCESS)
    failed = sum(1 for r in runs if r.status == ScraperRunStatus.FAILED)

    return {
        "total_runs": len(runs),
        "successful_runs": successful,
        "failed_runs": failed,
        "total_items_found": sum(r.items_found or 0 for r in runs),
        "total_items_added": sum(r.items_added or 0 for r in runs),
        "total_items_updated": sum(r.items_updated or 0 for r in runs),
        "total_items_errors": sum(r.items_errors or 0 for r in runs),
        "success_rate": f"{100 * successful / len(runs):.1f}%",
    }
