"""Celery application configuration."""
from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "lead_scraper",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.workers.scraper_worker",
        "app.workers.enrichment_worker",
        "app.workers.export_worker",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    task_routes={
        "app.workers.scraper_worker.*": {"queue": "scraping"},
        "app.workers.enrichment_worker.*": {"queue": "enrichment"},
        "app.workers.export_worker.*": {"queue": "export"},
    },
)
