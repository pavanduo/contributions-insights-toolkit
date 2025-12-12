"""
Pattern Filter - < 100 lines, methods < 15 lines.

Filters comments by automated patterns.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter
from src.config.filter_config import IGNORED_PATTERNS


class PatternFilter(IFilter):
    """
    Filters by pattern matching.
    
    SRP: Only filters patterns.
    """
    
    def __init__(self, patterns: List[str] = None):
        """Initialize with patterns."""
        self._patterns = (
            patterns if patterns
            else IGNORED_PATTERNS
        )
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """Filter out pattern matches."""
        return [
            c for c in comments
            if not self._matches(c)
        ]
    
    def get_filter_name(self) -> str:
        """Get filter name."""
        return "PatternFilter"
    
    def _matches(self, comment: Comment) -> bool:
        """Check if comment matches pattern."""
        body = comment.body.lower()
        return any(
            p.lower() in body
            for p in self._patterns
        )
