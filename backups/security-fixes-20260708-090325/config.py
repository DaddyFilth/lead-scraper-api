"""Application configuration."""
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Application
    APP_NAME: str = "lead-scraper-api"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: List[str] = ["*"]

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/lead_scraper"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # Redis / Celery
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # Scraper
    SCRAPER_TIMEOUT: int = 30
    SCRAPER_RATE_LIMIT_RPS: float = 1.0
    PLAYWRIGHT_HEADLESS: bool = True
    PROXY_ROTATION_ENABLED: bool = False

    # Enrichment APIs
    APOLLO_API_KEY: str = ""
    HUNTER_API_KEY: str = ""
    CLEARBIT_API_KEY: str = ""
    GOOGLE_MAPS_API_KEY: str = ""

    # Security
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production-32chars", min_length=16)
    API_KEY_HEADER: str = "X-API-Key"
    DEV_API_KEYS: str = "dev-key"

    @property
    def valid_api_keys(self) -> set[str]:
        """Return set of valid API keys from comma-separated string."""
        return set(k.strip() for k in self.DEV_API_KEYS.split(",") if k.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
