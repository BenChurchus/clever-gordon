"""Data extraction layer for loading data from multiple sources.

Organized by source type:
- api/     - REST API data sources (Members API, etc.)
- scrape/  - Web scraping sources (BPC, Wikipedia, etc.)
"""

from . import api
from . import scrape

__all__ = ["api", "scrape"]
