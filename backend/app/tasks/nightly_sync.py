import asyncio
import logging

from app.core.database import SessionLocal
from app.services.ingestion.sync_all import sync_all_data

logger = logging.getLogger(__name__)


async def run_sync_job():
    db = SessionLocal()
    try:
        result = await sync_all_data(db)
        logger.info("Nightly sync done: %s", result)
    except Exception as exc:
        logger.exception("Nightly sync failed: %s", exc)
    finally:
        db.close()


def schedule_sync(scheduler, minutes: int):
    scheduler.add_job(lambda: asyncio.create_task(run_sync_job()), "interval", minutes=minutes, id="sync_all_job", replace_existing=True)