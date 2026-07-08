"""Enumeration types."""
import enum


class LeadStatus(str, enum.Enum):
    PENDING = "pending"
    SCRAPED = "scraped"
    ENRICHING = "enriching"
    ENRICHED = "enriched"
    EXPORTED = "exported"
    FAILED = "failed"


class JobStatus(str, enum.Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobType(str, enum.Enum):
    SCRAPING = "scraping"
    ENRICHMENT = "enrichment"
    EXPORT = "export"


class ScraperSource(str, enum.Enum):
    GOOGLE_MAPS = "google_maps"
    APOLLO = "apollo"
    LINKEDIN = "linkedin"


class ExportFormat(str, enum.Enum):
    CSV = "csv"
    JSON = "json"
    GOOGLE_SHEETS = "google_sheets"
