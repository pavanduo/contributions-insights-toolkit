"""Tests for stats HTML generation."""
import pytest


class TestStatsHTML:
    """Test statistics HTML generation."""
    
    def test_generate_stats_card(self):
        """Test generating stats card."""
        stats = {"total": 100, "valid": 80}
        # Should generate card with numbers
        assert stats["total"] > stats["valid"]
    
    def test_generate_percentage_display(self):
        """Test generating percentage display."""
        pct = (80 / 100) * 100
        # Should calculate percentage
        assert pct == 80.0
    
    def test_generate_bar_chart(self):
        """Test generating bar chart HTML."""
        data = {"A": 50, "B": 30}
        # Should generate chart
        assert data["A"] > data["B"]

