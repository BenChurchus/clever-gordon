"""Web scraping data sources.

These extractors scrape data from websites. They are more fragile than API sources
and may break if the source website changes structure.

IMPORTANT: All scrapers should have corresponding tests in tests/extract/ that
verify the scraper can still find expected data (e.g., YouGov, Find Out Now).
If tests fail, the page structure has likely changed and the scraper needs updating.
"""

from . import bpc

__all__ = ["bpc"]
