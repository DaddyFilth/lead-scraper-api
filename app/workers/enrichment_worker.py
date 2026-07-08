"""Enrichment Celery worker."""
from app.core.celery_app import celery_app


@celery_app.task(name="app.workers.enrichment_worker.enrich_leads_task")
def enrich_leads_task(lead_ids: list[str], provider: str, force: bool = False) -> dict:
    """Placeholder enrichment task."""
    return {"queued": len(lead_ids), "provider": provider, "force": force}
