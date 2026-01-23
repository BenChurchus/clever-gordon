"""Tests for Wikipedia polls scraper.

These tests verify the scraper still works against the live Wikipedia page.
If they fail, the page structure has likely changed and the scraper needs updating.
"""

import pytest
from extract.scrape.bpc.wikipedia_polls import fetch_polls_tables, normalize_polls


class TestWikipediaPollsScraper:
    """Test Wikipedia polls scraper functionality."""

    @pytest.fixture(scope="class")
    def tables(self):
        """Fetch tables once for all tests in this class."""
        return fetch_polls_tables()

    @pytest.fixture(scope="class")
    def polls_df(self, tables):
        """Normalize tables once for all tests in this class."""
        return normalize_polls(tables)

    def test_scraper_returns_tables(self, tables):
        """Scraper should return polling tables."""
        assert len(tables) > 0, "Scraper returned no tables - page structure may have changed"

    def test_scraper_finds_yougov_polls(self, polls_df):
        """YouGov should appear in the polls (they poll frequently)."""
        pollsters = polls_df["pollster"].str.lower().unique()
        has_yougov = any("yougov" in p for p in pollsters if isinstance(p, str))
        assert has_yougov, (
            "YouGov not found in scraped polls - page structure may have changed. "
            f"Found pollsters: {list(pollsters)[:10]}..."
        )

    def test_scraper_finds_find_out_now_polls(self, polls_df):
        """Find Out Now should appear in the polls."""
        pollsters = polls_df["pollster"].str.lower().unique()
        has_fon = any("find out now" in p for p in pollsters if isinstance(p, str))
        assert has_fon, (
            "Find Out Now not found in scraped polls - page structure may have changed. "
            f"Found pollsters: {list(pollsters)[:10]}..."
        )

    def test_polls_have_party_percentages(self, polls_df):
        """Polls should have Labour and Conservative percentages."""
        assert "lab_pct" in polls_df.columns, "Missing Labour percentage column"
        assert "con_pct" in polls_df.columns, "Missing Conservative percentage column"

        # Check that at least some polls have valid percentages
        valid_lab = polls_df["lab_pct"].notna().sum()
        valid_con = polls_df["con_pct"].notna().sum()

        assert valid_lab > 10, f"Only {valid_lab} polls have Labour percentages"
        assert valid_con > 10, f"Only {valid_con} polls have Conservative percentages"

    def test_minimum_poll_count(self, polls_df):
        """Should have a reasonable number of polls."""
        assert len(polls_df) >= 50, (
            f"Only {len(polls_df)} polls found - expected at least 50. "
            "Page structure may have changed."
        )
