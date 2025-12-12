"""
Comment Analyzer (Refactored)

Facade that orchestrates comment filtering, categorization, and metrics.
Delegates to focused components (SRP).
"""

from typing import Dict, List

from src.analyzers.comment_filter import CommentFilter
from src.analyzers.comment_categorizer import CommentCategorizer
from src.analyzers.metrics_calculator import MetricsCalculator


class CommentAnalyzer:
    """Analyzes PR comments - orchestrates filtering, categorization, metrics."""
    
    def __init__(
        self,
        ignored_authors: List[str] = None,
        ignored_patterns: List[str] = None
    ):
        """Initialize with default rules."""
        self._default_ignored_authors = ignored_authors or [
            'duolingo', 'duolingo-jenkins', 'duolingo-wiz[bot]',
            'duolingo-wiz', 'sentry', 'emerge-tools'
        ]
        
        self._default_ignored_patterns = ignored_patterns or [
            r'seems legit\s*$',
            r'^risk assessment changed',
            r'no longer seems like you need my review',
            r'removing myself!',
            r"i'll unassign",
            r'perhaps you can reroll\?',
            r'seems valid',
            r'we are past the patch deadline'
        ]
    
    def analyze_comments(
        self,
        comments: List[Dict],
        filter_ai: bool = False
    ) -> Dict:
        """
        Complete analysis: filter, categorize, calculate metrics.
        
        Returns:
            Dict with 'valid', 'ignored', 'categories', 'stats'
        """
        # Filter comments
        comment_filter = CommentFilter(
            ignored_authors=self._default_ignored_authors,
            ignored_patterns=self._default_ignored_patterns,
            filter_ai_reviewers=filter_ai
        )
        
        filtered = comment_filter.filter_comments(comments)
        valid = filtered['valid']
        ignored = filtered['ignored']
        
        # Categorize valid comments
        categorizer = CommentCategorizer()
        categories = categorizer.categorize_all(valid)
        
        # Calculate metrics
        pr_count = len(set(c.get('pr_number') for c in comments if c.get('pr_number')))
        
        valid_metrics = MetricsCalculator.calculate(valid, pr_count)
        quality_metrics = MetricsCalculator.calculate_quality_score(
            len(valid),
            len(ignored)
        )
        
        return {
            'valid': valid,
            'ignored': ignored,
            'categories': categories,
            'stats': {
                **valid_metrics,
                **quality_metrics
            }
        }
