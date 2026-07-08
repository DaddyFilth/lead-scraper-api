"""Jobs endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.security import verify_api_key
from app.schemas.job import JobCreate, JobResponse
from app.services.job_service import JobService
from app.workers.scraper_worker import scrape_job_task

router = APIRouter()


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
async def create_job(payload: JobCreate, db: AsyncSession = Depends(get_db)):
    """Create a new scraping job."""
    service = JobService(db)
    return await service.create_job(payload)


@router.get("", response_model=list[JobResponse], dependencies=[Depends(verify_api_key)])
async def list_jobs(db: AsyncSession = Depends(get_db)):
    """List all jobs."""
    service = JobService(db)
    return await service.list_jobs()


@router.post("/{job_id}/start", dependencies=[Depends(verify_api_key)])
async def start_job(job_id: UUID, db: AsyncSession = Depends(get_db)):
    """Queue a scraping job for execution."""
    service = JobService(db)
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if job.status.value not in ("queued", "failed"):
        raise HTTPException(400, f"Job cannot be started from status: {job.status}")
    task = scrape_job_task.delay(str(job.id))
    await service.mark_started(job, task.id)
    return {"job_id": str(job.id), "task_id": task.id, "status": "queued"}
