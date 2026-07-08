"""Lead schemas."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from app.models.enums import LeadStatus, ScraperSource


class LeadResponse(BaseModel):
    """Lead response."""
    id: UUID
    job_id: UUID
    source: ScraperSource
    business_name: str
    phone: str | None = None
    email: str | None = None
    website: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    category: str | None = None
    confidence_score: int | None = None
    status: LeadStatus
    created_at: datetime

    class Config:
        from_attributes = True
