#!/usr/bin/env python3
"""Run Celery workers."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.celery_app import celery_app

if __name__ == "__main__":
    celery_app.start([
        "worker",
        "--loglevel=info",
        "--concurrency=4",
        "-Q", "scraping,enrichment,export,default",
    ])
