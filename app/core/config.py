"""Application configuration - HARDENED VERSION."""
from functools import lru_cache
import os
from typing import List

from pydantic import Field, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from environment variables with strict validation."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_file_encoding="utf-8")

    # =========================================================================
    # APPLICATION
    # =========================================================================
    APP_NAME: str = "lead-scraper-api"
    ENVIRONMENT: str = Field(default="development", description="development|staging|production")
    DEBUG: bool = Field(default=False, description="DEBUG should NEVER be True in production")
    LOG_LEVEL: str = "INFO"
    API_PREFIX: str = "/api/v1"

    @validator('LOG_LEVEL')
    def validate_log_level(cls, v):
        if os.getenv("ENVIRONMENT") == "production" and v.upper() == "DEBUG":
            raise ValueError("DEBUG logging not allowed in production")
        return v.upper()

    # =========================================================================
    # SECURITY (CRITICAL CHANGES)
    # =========================================================================
    SECRET_KEY: str = Field(
        default=os.getenv("SECRET_KEY"),
        description="REQUIRED: Generate with python -c 'import secrets; print(secrets.token_urlsafe(32))'"
    )

    @validator('SECRET_KEY')
    def validate_secret_key(cls, v):
        if not v and os.getenv("ENVIRONMENT") == "production":
            raise ValueError("SECRET_KEY must be set in production!")
        if len(v) < 32 and os.getenv("ENVIRONMENT") == "production":
            raise ValueError("SECRET_KEY must be at least 32 characters in production!")
        return v

    API_KEY_HEADER: str = "X-API-Key"
    DEV_API_KEY_HASHES: str = Field(default="", description="Comma-separated BCRYPT hashes of API keys")

    # =========================================================================
    # DATABASE
    # =========================================================================
    DATABASE_URL: str = Field(
        default=os.getenv("DATABASE_URL"),
        description="REQUIRED in production"
    )
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    @validator('DATABASE_URL')
    def validate_database_url(cls, v):
        if "postgres:postgres@" in v and os.getenv("ENVIRONMENT") == "production":
            raise ValueError("Cannot use default postgres credentials in production!")
        return v

    # =========================================================================
    # REDIS / CELERY
    # =========================================================================
    REDIS_URL: str = Field(default=os.getenv("REDIS_URL"))
    CELERY_BROKER_URL: str = Field(default=os.getenv("CELERY_BROKER_URL"))
    CELERY_RESULT_BACKEND: str = Field(default=os.getenv("CELERY_RESULT_BACKEND"))

    # =========================================================================
    # CORS (FIXED - NO MORE WILDCARD)
    # =========================================================================
    @validator('CORS_ORIGINS', pre=True)
    def validate_cors_origins(cls, v):
        if isinstance(v, str):
            origins = [origin.strip() for origin in v.split(",") if origin.strip()]
            if "*" in origins and os.getenv("ENVIRONMENT") == "production":
                raise ValueError("Wildcard (*) CORS origins not allowed in production!")
            return origins
        return v

    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000"],
        description="Comma-separated list of allowed origins"
    )

    # =========================================================================
    # SCRAPER CONFIGURATION
    # =========================================================================
    SCRAPER_TIMEOUT: int = 30
    SCRAPER_RATE_LIMIT_RPS: float = Field(default=0.5, description="Reduce from 1.0 to be safer")
    SCRAPER_INITIAL_DELAY: int = 3
    SCRAPER_MAX_RETRIES: int = 3
    SCRAPER_BACKOFF_MULTIPLIER: float = 2.0
    PLAYWRIGHT_HEADLESS: bool = True
    PROXY_ROTATION_ENABLED: bool = False
    PROXY_URLS: str = Field(default="")

    # =========================================================================
    # ENRICHMENT APIs
    # =========================================================================
    APOLLO_API_KEY: str = Field(default=os.getenv("APOLLO_API_KEY", ""))
    HUNTER_API_KEY: str = Field(default=os.getenv("HUNTER_API_KEY", ""))
    CLEARBIT_API_KEY: str = Field(default=os.getenv("CLEARBIT_API_KEY", ""))
    GOOGLE_MAPS_API_KEY: str = Field(default=os.getenv("GOOGLE_MAPS_API_KEY", ""))

    # =========================================================================
    # LEGAL COMPLIANCE FLAGS
    # =========================================================================
    ROBOTS_TXT_OBEY: bool = Field(default=True)
    PII_DATA_RETENTION_DAYS: int = Field(default=90)
    GDPR_DELETION_EMAIL: str = Field(default="privacy@yourdomain.com")

    @property
    def valid_api_key_hashes(self) -> set[str]:
        return set(h.strip() for h in self.DEV_API_KEY_HASHES.split(",") if h.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
