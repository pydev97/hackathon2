"""APScheduler setup: cron job to lock menus past cutoff."""
import structlog
from datetime import date, datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from src.infrastructure.db import SessionLocal
from src.infrastructure.repositories.menu_repository import MenuRepository

logger = structlog.get_logger()

scheduler = AsyncIOScheduler()


async def lock_menus_past_cutoff() -> None:
    """Lock all open menus whose cutoff time has passed."""
    async with SessionLocal() as session:
        try:
            repo = MenuRepository(session)
            now = datetime.now(timezone.utc)
            count = await repo.lock_open_menus_past_cutoff(
                now_date=now.date(),
                now_time=now.timetz(),
            )
            await session.commit()
            if count > 0:
                logger.info("menus_locked_by_cron", count=count)
        except Exception:
            await session.rollback()
            logger.exception("cron_lock_menus_failed")


def start_scheduler() -> None:
    """Start the scheduler with menu lock cron job (every minute)."""
    scheduler.add_job(
        lock_menus_past_cutoff,
        "interval",
        minutes=1,
        id="lock_menus_past_cutoff",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("scheduler_started")


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("scheduler_stopped")
