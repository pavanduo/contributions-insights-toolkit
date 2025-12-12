"""
Tests for MetricsCalculator
"""

import pytest
from src.analyzers.metrics_calculator import MetricsCalculator


class TestMetricsCalculator:
    """Test metrics calculation logic."""
    
    def test_basic_metrics(self):
        """Should calculate basic metrics."""
        comments = [
            {'author': 'user1', 'pr_number': 1},
            {'author': 'user2', 'pr_number': 1},
            {'author': 'user1', 'pr_number': 2}
        ]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=2)
        
        assert metrics['total'] == 3
        assert metrics['pr_count'] == 2
        assert metrics['avg_per_pr'] == 1.5
    
    def test_zero_prs(self):
        """Should handle zero PRs gracefully."""
        metrics = MetricsCalculator.calculate([], pr_count=0)
        
        assert metrics['total'] == 0
        assert metrics['avg_per_pr'] == 0
    
    def test_author_distribution(self):
        """Should calculate author distribution."""
        comments = [
            {'author': 'user1', 'pr_number': 1},
            {'author': 'user1', 'pr_number': 2},
            {'author': 'user2', 'pr_number': 1},
            {'author': 'user3', 'pr_number': 3}
        ]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=3)
        
        assert metrics['unique_authors'] == 3
        assert len(metrics['top_authors']) == 3
        
        # user1 should be first (2 comments)
        assert metrics['top_authors'][0][0] == 'user1'
        assert metrics['top_authors'][0][1] == 2
    
    def test_top_authors_limit(self):
        """Should limit top authors to 10."""
        comments = [{'author': f'user{i}', 'pr_number': 1} for i in range(15)]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=1)
        
        assert metrics['unique_authors'] == 15
        assert len(metrics['top_authors']) == 10  # Limited to 10
    
    def test_pr_distribution(self):
        """Should calculate PR distribution."""
        comments = [
            {'author': 'u1', 'pr_number': 1},
            {'author': 'u2', 'pr_number': 1},
            {'author': 'u3', 'pr_number': 1},
            {'author': 'u4', 'pr_number': 2},
            {'author': 'u5', 'pr_number': 3}
        ]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=3)
        
        assert metrics['prs_with_comments'] == 3
        assert metrics['max_comments_per_pr'] == 3
        assert metrics['min_comments_per_pr'] == 1
    
    def test_quality_score(self):
        """Should calculate quality score."""
        metrics = MetricsCalculator.calculate_quality_score(
            valid_count=80,
            ignored_count=20
        )
        
        assert metrics['valid_count'] == 80
        assert metrics['ignored_count'] == 20
        assert metrics['total_count'] == 100
        assert metrics['valid_percentage'] == 80.0
        assert metrics['ignored_percentage'] == 20.0
    
    def test_quality_score_zero_total(self):
        """Should handle zero total gracefully."""
        metrics = MetricsCalculator.calculate_quality_score(
            valid_count=0,
            ignored_count=0
        )
        
        assert metrics['valid_percentage'] == 0
        assert metrics['ignored_percentage'] == 0
    
    def test_missing_pr_number(self):
        """Should handle comments without PR numbers."""
        comments = [
            {'author': 'u1', 'pr_number': 1},
            {'author': 'u2'},  # Missing pr_number
            {'author': 'u3', 'pr_number': None}  # None pr_number
        ]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=1)
        
        # Should not crash
        assert metrics['total'] == 3
        assert metrics['prs_with_comments'] == 1
    
    def test_missing_author(self):
        """Should handle comments with missing author."""
        comments = [
            {'author': 'user1', 'pr_number': 1},
            {'pr_number': 2},  # Missing author
            {'author': None, 'pr_number': 3}  # None author
        ]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=3)
        
        assert metrics['unique_authors'] == 2  # user1 + 'Unknown'
    
    def test_rounding(self):
        """Should round avg_per_pr to 2 decimals."""
        comments = [{'author': 'u', 'pr_number': 1}]
        
        metrics = MetricsCalculator.calculate(comments, pr_count=3)
        
        assert metrics['avg_per_pr'] == 0.33  # 1/3 rounded to 2 decimals
