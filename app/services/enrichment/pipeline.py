"""Enrichment pipeline."""


class EnrichmentPipeline:
    """Basic enrichment that adds domain inference."""

    async def enrich_many(self, leads: list[dict]) -> list[dict]:
        for lead in leads:
            website = lead.get("website") or ""
            domain = (
                website.replace("https://", "").replace("http://", "").split("/")[0]
                if website
                else None
            )
            lead["enriched_data"] = {
                "domain": domain,
                "company_size_guess": "small_business",
            }
        return leads
