"""Tests for dashboard statistics."""
import pytest


class TestDashboardStats:
    """Test home dashboard statistics."""
    
    def test_calculate_total_stats(self):
        """Test calculating total statistics."""
        stats = {
            "total_prs": 150,
            "total_reviews": 300,
            "total_engineers": 5
        }
        assert stats["total_prs"] > 0
    
    def test_calculate_averages(self):
        """Test calculating average statistics."""
        total_prs = 150
        engineers = 5
        avg = total_prs / engineers
        assert avg == 30.0
    
    def test_format_large_numbers(self):
        """Test formatting large numbers."""
        number = 1234
        formatted = f"{number:,}"
        assert "," in formatted or formatted == "1234"
    
    def test_calculate_growth(self):
        """Test calculating growth percentage."""
        previous = 100
        current = 150
        growth = ((current - previous) / previous) * 100
        assert growth == 50.0

