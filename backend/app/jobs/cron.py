"""APScheduler cron job definitions for background pipeline execution."""

import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import settings
from app.core.database import async_session
from app.services.orchestrator import run_full_pipeline
from app.services.pre_execution import run_pre_execution_sweep

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def _ingestion_job():
    """Cron job: Run the full ingestion pipeline."""
    logger.info("[CRON] Starting ingestion job...")
    async with async_session() as db:
        try:
            summary = await run_full_pipeline(db)
            logger.info(f"[CRON] Ingestion complete: {summary}")
        except Exception as e:
            logger.error(f"[CRON] Ingestion job failed: {e}", exc_info=True)


async def _pre_execution_job():
    """Cron job: Run the pre-execution sweep."""
    logger.info("[CRON] Starting pre-execution sweep...")
    async with async_session() as db:
        try:
            count = await run_pre_execution_sweep(db)
            logger.info(f"[CRON] Pre-execution sweep complete: {count} tasks processed")
        except Exception as e:
            logger.error(f"[CRON] Pre-execution sweep failed: {e}", exc_info=True)


def start_scheduler():
    """Initialize and start the APScheduler with cron jobs."""
    # Ingestion pipeline: runs every hour (configurable)
    scheduler.add_job(
        _ingestion_job,
        "interval",
        seconds=settings.INGESTION_INTERVAL_SECONDS,
        id="ingestion_pipeline",
        name="Inbox Scan & Task Ingestion",
        replace_existing=True,
    )

    # Pre-execution sweep: runs every 10 minutes (configurable)
    scheduler.add_job(
        _pre_execution_job,
        "interval",
        seconds=settings.PRE_EXECUTION_INTERVAL_SECONDS,
        id="pre_execution_sweep",
        name="Pre-Execution Sweep",
        replace_existing=True,
    )

    scheduler.start()
    logger.info(
        f"[CRON] Scheduler started — "
        f"Ingestion every {settings.INGESTION_INTERVAL_SECONDS}s, "
        f"Pre-execution every {settings.PRE_EXECUTION_INTERVAL_SECONDS}s"
    )


def stop_scheduler():
    """Gracefully shut down the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("[CRON] Scheduler stopped")
