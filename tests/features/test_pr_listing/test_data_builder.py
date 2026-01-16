"""Tests for PR listing data builder."""
import pytest
from src.features.pr_listing.generators.data_builder import (
    build_pr_data,
    format_pr_for_display,
    group_by_tier
)


class TestDataBuilder:
    """Test PR data building functionality."""
    
    @pytest.fixture
    def sample_prs(self):
        """Sample PR data."""
        return [
            {'number': 1, 'title': 'PR 1', 'author': 'user1', 'mergedAt': '2024-01-01'},
            {'number': 2, 'title': 'PR 2', 'author': 'user2', 'mergedAt': '2024-01-02'},
        ]
    
    def test_build_pr_data_basic(self, sample_prs):
        """Test basic PR data building."""
        result = build_pr_data(sample_prs)
        assert result is not None
        assert isinstance(result, (dict, list))
    
    def test_format_pr_for_display(self):
        """Test PR formatting for display."""
        pr = {'number': 123, 'title': 'Test PR', 'author': 'testuser'}
        formatted = format_pr_for_display(pr)
        assert formatted is not None
        assert 'number' in formatted or 'title' in formatted
    
    def test_group_by_tier(self, sample_prs):
        """Test grouping PRs by tier."""
        grouped = group_by_tier(sample_prs)
        assert grouped is not None
        assert isinstance(grouped, dict)

