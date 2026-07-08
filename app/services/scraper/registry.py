"""Scraper registry."""
from app.models.enums import ScraperSource
from app.services.scraper.google_maps import GoogleMapsScraper

SCRAPER_REGISTRY: dict[ScraperSource, type] = {
    ScraperSource.GOOGLE_MAPS: GoogleMapsScraper,
}


def get_scraper(source: ScraperSource) -> GoogleMapsScraper:
    """Return instantiated scraper for a source."""
    cls = SCRAPER_REGISTRY.get(source)
    if not cls:
        raise ValueError(f"Unsupported scraper source: {source}")
    return cls()
