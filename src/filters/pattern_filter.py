"""
Pattern Filter implementation.

Filters out comments matching automated patterns.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter
from src.config.constants import FilterPatterns


class PatternFilter(IFilter):
    """
    Filters out comments matching automated patterns.
    
    Follows Single Responsibility Principle - only filters by pattern.
    Part of Chain of Responsibility pattern.
    """
    
    def __init__(self, patterns: List[str] = None):
        """
        Initialize pattern filter.
        
        Args:
            patterns: List of patterns to filter (optional, uses defaults)
        """
        self._patterns = (
            patterns if patterns is not None
            else FilterPatterns.IGNORED_PATTERNS
        )
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """
        Filter out comments matching automated patterns.
        
        Args:
            comments: List of all comments
            
        Returns:
            List of comments with pattern-matched comments removed
        """
        return [
            comment for comment in comments
            if not self._matches_pattern(comment)
        ]
    
    def get_filter_name(self) -> str:
        """Get filter name for logging/debugging."""
        return "PatternFilter"
    
    def _matches_pattern(self, comment: Comment) -> bool:
        """
        Check if comment matches any ignored pattern.
        
        Small, focused private method (Clean Code principle).
        """
        body_lower = comment.body.lower()
        return any(
            pattern.lower() in body_lower
            for pattern in self._patterns
        )

