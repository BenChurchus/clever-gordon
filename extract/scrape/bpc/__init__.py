"""British Polling Council and Wikipedia polling data scrapers.

Sources:
- BPC Members: https://www.britishpollingcouncil.org/officers-members/
- Wikipedia Polls: https://en.wikipedia.org/wiki/Opinion_polling_for_the_next_United_Kingdom_general_election
"""

from .bpc_pollsters import fetch_bpc_members, extract_and_save as extract_pollsters
from .wikipedia_polls import fetch_polls_tables, extract_and_save as extract_polls

__all__ = [
    "fetch_bpc_members",
    "extract_pollsters",
    "fetch_polls_tables",
    "extract_polls",
]
