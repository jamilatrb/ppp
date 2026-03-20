from fastapi import APIRouter

from app.api.v1.routes.admin import router as admin_router
from app.api.v1.routes.analytics import router as analytics_router
from app.api.v1.routes.datasets import router as datasets_router
from app.api.v1.routes.geography import router as geography_router
from app.api.v1.routes.resources import router as resources_router
from app.api.v1.routes.themes import router as themes_router
from app.api.v1.routes.indicators import router as indicators_router  
from app.api.v1.routes.exports import router as exports_router
from app.api.v1.routes.ml import router as ml_router

api_router = APIRouter()

api_router.include_router(themes_router)
api_router.include_router(datasets_router)
api_router.include_router(resources_router)
api_router.include_router(analytics_router)
api_router.include_router(geography_router)
api_router.include_router(admin_router)
api_router.include_router(indicators_router)  
api_router.include_router(exports_router)
api_router.include_router(ml_router)