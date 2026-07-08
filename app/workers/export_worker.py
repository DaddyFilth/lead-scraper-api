"""Export Celery worker."""
from app.core.celery_app import celery_app


@celery_app.task(name="app.workers.export_worker.export_leads_task")
def export_leads_task(lead_ids: list[str], format: str, filename: str | None = None) -> dict:
    """Placeholder export task."""
    return {"queued": len(lead_ids), "format": format, "filename": filename}
