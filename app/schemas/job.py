"""Job schemas."""
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import JobStatus, JobType, ScraperSource


class JobCreate(BaseModel):
    """Create a new scraping job."""
    name: str = Field(..., min_length=1, max_length=255)
    job_type: JobType = JobType.SCRAPING
    source: ScraperSource
    config: dict[str, Any] = Field(default_factory=dict)


class JobResponse(BaseModel):
    """Job response."""
    id: UUID
    name: str
    job_type: JobType
    status: JobStatus
    source: ScraperSource | None = None
    config: dict[str, Any]
    total_items: int
    processed_items: int
    successful_items: int
    failed_items: int
    task_id: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True
