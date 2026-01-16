"""Tests for PR statistics calculation."""
import pytest
from src.features.pr_listing.generators.stats_calculator import (
    calculate_pr_stats,
    calculate_time_distribution,
    get_quality_score
)


class TestStatsCalculator:
    """Test PR statistics calculations."""
    
    def test_calculate_pr_stats_empty(self):
        """Test stats calculation with no PRs."""
        stats = calculate_pr_stats([])
        assert stats['total'] == 0
        assert stats['merged'] == 0
        assert stats['open'] == 0
    
    def test_calculate_pr_stats_basic(self):
        """Test basic PR stats calculation."""
        prs = [
            {'state': 'merged', 'title': 'PR 1'},
            {'state': 'merged', 'title': 'PR 2'},
            {'state': 'open', 'title': 'PR 3'},
        ]
        stats = calculate_pr_stats(prs)
        assert stats['total'] == 3
        assert stats['merged'] == 2
        assert stats['open'] == 1
    
    def test_time_distribution(self):
        """Test time distribution calculation."""
        prs = [
            {'createdAt': '2024-01-01T10:00:00Z'},
            {'createdAt': '2024-01-15T10:00:00Z'},
            {'createdAt': '2024-02-01T10:00:00Z'},
        ]
        dist = calculate_time_distribution(prs)
        assert len(dist) > 0
        assert all(isinstance(v, int) for v in dist.values())
    
    def test_quality_score_perfect(self):
        """Test quality score for perfect PRs."""
        score = get_quality_score(reviews=10, comments=20, merged=True)
        assert score >= 90
        assert score <= 100
    
    def test_quality_score_low(self):
        """Test quality score for low-quality PRs."""
        score = get_quality_score(reviews=0, comments=0, merged=False)
        assert score < 50
    
    def test_quality_score_moderate(self):
        """Test quality score for moderate PRs."""
        score = get_quality_score(reviews=2, comments=5, merged=True)
        assert 50 <= score < 90
