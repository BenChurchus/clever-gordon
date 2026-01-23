"""Tests for BPC pollster scraper.

These tests verify the scraper still works against the live website.
If they fail, the page structure has likely changed and the scraper needs updating.
"""

import pytest
from extract.scrape.bpc.bpc_pollsters import fetch_bpc_members


class TestBPCScraper:
    """Test BPC website scraper functionality."""

    @pytest.fixture(scope="class")
    def members(self):
        """Fetch members once for all tests in this class."""
        return fetch_bpc_members()

    def test_scraper_returns_results(self, members):
        """Scraper should return a non-empty list."""
        assert len(members) > 0, "Scraper returned no results - page structure may have changed"

    def test_scraper_finds_yougov(self, members):
        """YouGov should be in the results (founding member, unlikely to leave)."""
        pollster_names = [m["pollster_name"] for m in members]
        assert "YouGov" in pollster_names, (
            "YouGov not found in scraped results - page structure may have changed. "
            f"Found pollsters: {pollster_names[:5]}..."
        )

    def test_scraper_finds_find_out_now(self, members):
        """Find Out Now should be in the results."""
        pollster_names = [m["pollster_name"] for m in members]
        assert "Find Out Now" in pollster_names, (
            "Find Out Now not found in scraped results - page structure may have changed. "
            f"Found pollsters: {pollster_names[:5]}..."
        )

    def test_scraper_returns_expected_fields(self, members):
        """Each member should have required fields."""
        required_fields = ["pollster_name", "representative_name", "is_current_member"]

        for member in members[:5]:  # Check first 5
            for field in required_fields:
                assert field in member, f"Missing field '{field}' in member data"

    def test_minimum_member_count(self, members):
        """Should have at least 30 members (there were 39 as of Jan 2026)."""
        assert len(members) >= 30, (
            f"Only {len(members)} members found - expected at least 30. "
            "Page structure may have changed or members may have left."
        )
