from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import get_settings

settings = get_settings()
scheduler = AsyncIOScheduler()