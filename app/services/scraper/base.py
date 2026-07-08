"""Scraper base class."""
from abc import ABC, abstractmethod
from typing import Any


class BaseScraper(ABC):
    """Abstract base for all scrapers."""

    @abstractmethod
    async def scrape(self, config: dict[str, Any]) -> list[dict[str, Any]]:
        """Return list of raw lead dicts."""
        raise NotImplementedError
