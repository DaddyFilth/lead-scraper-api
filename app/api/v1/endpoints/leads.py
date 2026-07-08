"""Leads endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.security import verify_api_key
from app.schemas.lead import LeadResponse
from app.services.lead_service import LeadService

router = APIRouter()


@router.get("/job/{job_id}", response_model=list[LeadResponse], dependencies=[Depends(verify_api_key)])
async def leads_by_job(job_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get leads for a specific job."""
    service = LeadService(db)
    return await service.list_by_job(job_id)
