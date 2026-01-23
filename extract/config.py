"""Configuration for data extraction layer."""

from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
SEEDS_DIR = PROJECT_ROOT / "seeds"

# API Sources
API_SOURCES = {
    "parliament": {
        "name": "UK Parliament Members API",
        "base_url": "https://members-api.parliament.uk/api",
        "docs_url": "https://members-api.parliament.uk/index.html",
        "rate_limit": 0.1,  # seconds between requests
    },
}

# Scrape Sources
SCRAPE_SOURCES = {
    "bpc": {
        "name": "British Polling Council",
        "url": "https://www.britishpollingcouncil.org/officers-members/",
        "test_entities": ["YouGov", "Find Out Now"],  # Must appear in output
    },
    "wikipedia_polls": {
        "name": "Wikipedia UK Opinion Polls",
        "url": "https://en.wikipedia.org/wiki/Opinion_polling_for_the_next_United_Kingdom_general_election",
        "test_entities": ["YouGov", "Find Out Now"],  # Must appear in output
    },
}

# User agent for web requests
USER_AGENT = "Mozilla/5.0 (compatible; CleverGordon/1.0; +https://github.com/BenChurchus/clever-gordon)"
