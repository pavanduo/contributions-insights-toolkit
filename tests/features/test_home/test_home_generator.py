"""Tests for home page generation."""
import pytest
from src.features.home.generators.home_generator import (
    generate_home_page,
    get_summary_stats
)


class TestHomeGenerator:
    """Test home page generation functionality."""
    
    @pytest.fixture
    def sample_data(self):
        """Sample data for home page."""
        return {
            'engineers': [
                {'username': 'eng1', 'prs': 50},
                {'username': 'eng2', 'prs': 30},
            ],
            'total_prs': 80,
            'total_reviews': 150,
        }
    
    def test_generate_home_page_basic(self, sample_data):
        """Test basic home page generation."""
        html = generate_home_page(sample_data)
        assert html is not None
        assert isinstance(html, str)
        assert len(html) > 0
    
    def test_generate_home_page_empty(self):
        """Test home page generation with empty data."""
        html = generate_home_page({})
        assert html is not None
        assert isinstance(html, str)
    
    def test_get_summary_stats(self, sample_data):
        """Test summary statistics calculation."""
        stats = get_summary_stats(sample_data)
        assert stats is not None
        assert 'total_prs' in stats or 'summary' in stats
    
    def test_get_summary_stats_empty(self):
        """Test summary stats with empty data."""
        stats = get_summary_stats({})
        assert stats is not None
