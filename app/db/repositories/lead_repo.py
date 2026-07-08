"""Lead repository."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.lead import Lead


class LeadRepository:
    """Data access for leads."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_job(self, job_id: UUID) -> list[Lead]:
        result = await self.db.execute(
            select(Lead).where(Lead.job_id == job_id).order_by(Lead.created_at.desc())
        )
        return list(result.scalars().all())
