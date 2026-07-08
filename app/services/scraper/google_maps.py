"""Google Maps scraper (stub implementation)."""
import asyncio
import random

from app.services.scraper.base import BaseScraper


class GoogleMapsScraper(BaseScraper):
    """Stub scraper that returns realistic sample data."""

    async def scrape(self, config: dict) -> list[dict]:
        await asyncio.sleep(0.5)
        query = config.get("query", "contractors")
        location = config.get("location", "Oklahoma")
        max_results = min(int(config.get("max_results", 25)), 200)
        results: list[dict] = []
        for i in range(max_results):
            results.append({
                "source_id": f"gmap_{i + 1}",
                "source_url": f"https://maps.google.com/?q={query.replace(' ', '+')}",
                "business_name": f"{query.title()} Prospect {i + 1}",
                "phone": f"(555) 010-{1000 + i}",
                "website": f"https://example{i + 1}.com",
                "address": f"{100 + i} Main St",
                "city": location.split(",")[0],
                "state": location.split(",")[-1].strip() if "," in location else "OK",
                "category": query,
                "raw_data": {"rating": round(random.uniform(3.5, 5.0), 1)},
            })
        return results
