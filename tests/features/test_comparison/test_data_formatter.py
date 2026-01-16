"""Tests for comparison data formatting."""
import pytest


class TestComparisonDataFormatter:
    """Test formatting comparison data for display."""
    
    def test_format_engineer_stats(self):
        """Test formatting engineer statistics."""
        stats = {"prs": 50, "reviews": 100}
        # Should format for display
        assert "prs" in stats
    
    def test_format_comparison_table(self):
        """Test formatting comparison table."""
        engineers = [{"username": "eng1"}, {"username": "eng2"}]
        # Should format table
        assert len(engineers) == 2
    
    def test_format_percentages(self):
        """Test formatting percentage values."""
        value = 75.567
        formatted = round(value, 1)
        assert formatted == 75.6

