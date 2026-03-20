from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "SmartMedina API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    BACKEND_CORS_ORIGINS: List[str] | str = ["http://localhost:5173"]

    DATABASE_URL: str = "sqlite:///./smartmedina.db"
    CKAN_BASE_URL: str = "https://data.gov.ma/data/api/3/action"
    SYNC_ON_STARTUP: bool = True
    SYNC_INTERVAL_MINUTES: int = 180
    REQUEST_TIMEOUT: int = 45
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_ENABLED: bool = True
    REDIS_TTL_SECONDS: int = 900
    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [item.strip() for item in v.split(",") if item.strip()]
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()