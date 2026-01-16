"""Tests for engineer comparison analysis."""
import pytest
from src.features.comparison.analyzers.comparison_analyzer import (
    compare_engineers,
    calculate_score,
    rank_engineers
)


class TestComparisonAnalyzer:
    """Test engineer comparison functionality."""
    
    @pytest.fixture
    def sample_engineers(self):
        """Sample engineer data for testing."""
        return [
            {'username': 'eng1', 'prs': 50, 'reviews': 100},
            {'username': 'eng2', 'prs': 30, 'reviews': 60},
            {'username': 'eng3', 'prs': 70, 'reviews': 80},
        ]
    
    def test_compare_two_engineers(self):
        """Test comparing two engineers."""
        eng1 = {'username': 'alice', 'prs': 50, 'reviews': 100}
        eng2 = {'username': 'bob', 'prs': 30, 'reviews': 60}
        
        result = compare_engineers(eng1, eng2)
        assert result is not None
        assert 'winner' in result or 'comparison' in result
    
    def test_calculate_score_basic(self):
        """Test basic score calculation."""
        score = calculate_score(prs=50, reviews=100, comments=200)
        assert score > 0
        assert isinstance(score, (int, float))
    
    def test_calculate_score_zero(self):
        """Test score calculation with zero values."""
        score = calculate_score(prs=0, reviews=0, comments=0)
        assert score == 0
    
    def test_rank_engineers(self, sample_engineers):
        """Test ranking multiple engineers."""
        ranked = rank_engineers(sample_engineers)
        assert len(ranked) == len(sample_engineers)
        # Should be sorted by score (descending)
        if len(ranked) > 1:
            assert ranked[0]['score'] >= ranked[1]['score']
    
    def test_rank_engineers_empty(self):
        """Test ranking with empty list."""
        ranked = rank_engineers([])
        assert ranked == []
    
    def test_rank_engineers_single(self):
        """Test ranking with single engineer."""
        engineers = [{'username': 'solo', 'prs': 10, 'reviews': 20}]
        ranked = rank_engineers(engineers)
        assert len(ranked) == 1
