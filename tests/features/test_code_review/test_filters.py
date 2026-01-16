"""Tests for code review filters."""
import pytest


class TestCodeReviewFilters:
    """Test code review filtering logic."""
    
    def test_filter_empty_comments(self):
        """Test filtering empty comments."""
        comments = [
            {"body": "Good comment"},
            {"body": ""},
            {"body": "Another comment"},
        ]
        filtered = [c for c in comments if c["body"]]
        assert len(filtered) == 2
    
    def test_filter_short_comments(self):
        """Test filtering short comments."""
        comments = [
            {"body": "Long enough comment for analysis"},
            {"body": "OK"},
        ]
        filtered = [c for c in comments if len(c["body"]) >= 10]
        assert len(filtered) == 1
    
    def test_filter_bot_comments(self):
        """Test filtering bot-generated comments."""
        comments = [
            {"user": {"login": "bot-user"}},
            {"user": {"login": "human"}},
        ]
        filtered = [c for c in comments if "bot" not in c["user"]["login"]]
        assert len(filtered) == 1

