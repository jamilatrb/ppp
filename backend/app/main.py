import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import Base, engine, SessionLocal
from app.services.ingestion.sync_all import sync_all_data
from app.tasks.nightly_sync import schedule_sync
from app.tasks.scheduler import scheduler
from app.core.redis_client import redis_cache

settings = get_settings()

app = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {"message": "SmartMedina API is running"}


@app.on_event("startup")
async def on_startup():
    Base.metadata.create_all(bind=engine)

    if settings.REDIS_ENABLED:
        redis_cache.is_available()

    # عطّل ال-ingestion مؤقتًا باش السيرفر يطلع
    # من بعد نرجعو نفعّلوها ملي نصلحو ingestion مزيان
    # if settings.SYNC_ON_STARTUP:
    #     db = SessionLocal()
    #     try:
    #         await sync_all_data(db)
    #     finally:
    #         db.close()

    if not scheduler.running:
        schedule_sync(scheduler, settings.SYNC_INTERVAL_MINUTES)
        scheduler.start()


@app.on_event("shutdown")
def on_shutdown():
    if scheduler.running:
        scheduler.shutdown()