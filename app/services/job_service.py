"""Job service."""
from datetime import datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import JobStatus
from app.models.job import Job
from app.schemas.job import JobCreate


class JobService:
    """Business logic for jobs."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_job(self, payload: JobCreate) -> Job:
        """Create a new job."""
        job = Job(**payload.model_dump(), status=JobStatus.QUEUED)
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def get_job(self, job_id: UUID) -> Job | None:
        """Get job by ID."""
        result = await self.db.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def list_jobs(self) -> list[Job]:
        """List all jobs, newest first."""
        result = await self.db.execute(select(Job).order_by(Job.created_at.desc()))
        return list(result.scalars().all())

    async def mark_started(self, job: Job, task_id: str | None = None) -> Job:
        """Mark job as running."""
        job.status = JobStatus.RUNNING
        job.task_id = task_id
        job.started_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(job)
        return job
