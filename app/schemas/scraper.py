"""Scraper configuration schemas."""
from pydantic import BaseModel, Field


class GoogleMapsScrapeConfig(BaseModel):
    """Google Maps scraper configuration."""
    query: str = Field(..., examples=["roofing contractors"])
    location: str = Field(..., examples=["Oklahoma City, OK"])
    max_results: int = Field(default=25, ge=1, le=200)
