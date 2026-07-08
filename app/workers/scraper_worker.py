"""Scraper Celery worker."""
import asyncio
from datetime import datetime
from uuid import UUID

from sqlalchemy import select

from app.core.celery_app import celery_app
from app.core.database import async_session_maker
from app.models.enums import JobStatus, LeadStatus
from app.models.job import Job
from app.models.lead import Lead
from app.services.scraper.registry import get_scraper


@celery_app.task(name="app.workers.scraper_worker.scrape_job_task")
def scrape_job_task(job_id: str) -> dict:
    """Celery task wrapper."""
    return asyncio.run(_scrape_job(job_id))


async def _scrape_job(job_id: str) -> dict:
    """Actual scraping logic."""
    async with async_session_maker() as db:
        result = await db.execute(select(Job).where(Job.id == UUID(job_id)))
        job = result.scalar_one()
        scraper = get_scraper(job.source)
        rows = await scraper.scrape(job.config)
        job.total_items = len(rows)
        for row in rows:
            lead = Lead(
                job_id=job.id,
                source=job.source,
                source_url=row.get("source_url"),
                source_id=row.get("source_id"),
                business_name=row.get("business_name"),
                phone=row.get("phone"),
                email=row.get("email"),
                website=row.get("website"),
                address=row.get("address"),
                city=row.get("city"),
                state=row.get("state"),
                category=row.get("category"),
                raw_data=row.get("raw_data"),
                status=LeadStatus.SCRAPED,
            )
            db.add(lead)
            job.processed_items += 1
            job.successful_items += 1
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.utcnow()
        await db.commit()
        return {"job_id": job_id, "inserted": len(rows)}
