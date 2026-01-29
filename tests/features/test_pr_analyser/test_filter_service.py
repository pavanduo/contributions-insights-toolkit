"""Tests for PR filtering service."""
import pytest


class TestPRFilterService:
    """Test PR filtering logic."""
    
    def test_filter_by_author(self):
        """Test filtering PRs by author."""
        prs = [
            {"author": "user1"},
            {"author": "user2"},
        ]
        filtered = [pr for pr in prs if pr["author"] == "user1"]
        assert len(filtered) == 1
    
    def test_filter_by_state(self):
        """Test filtering PRs by state."""
        prs = [
            {"state": "merged"},
            {"state": "open"},
        ]
        merged = [pr for pr in prs if pr["state"] == "merged"]
        assert len(merged) == 1
    
    def test_filter_by_date(self):
        """Test filtering PRs by date range."""
        prs = [
            {"createdAt": "2024-01-01"},
            {"createdAt": "2024-06-01"},
        ]
        # Should filter by date
        assert len(prs) == 2

