"""
Generic Comment Filter - OCP Compliant.

Single implementation, data-driven behavior.
Open for extension (new config), closed for modification.
"""

from typing import List, Callable
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter


class CommentFilter(IFilter):
    """
    Generic filter - fully data-driven.
    
    OCP: Add new filters via config, no code changes.
    Zero conditional code.
    """
    
    def __init__(
        self,
        name: str,
        patterns: List[str],
        extractor: Callable[[Comment], str]
    ):
        """
        Initialize with configuration.
        
        Args:
            name: Filter name
            patterns: Patterns to match
            extractor: Function to extract searchable text
        """
        self._name = name
        self._patterns = patterns
        self._extractor = extractor
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """Filter using configured behavior."""
        return [
            c for c in comments
            if not self._matches(c)
        ]
    
    def get_filter_name(self) -> str:
        """Get configured name."""
        return self._name
    
    def _matches(self, comment: Comment) -> bool:
        """Check if comment matches patterns."""
        text = self._extractor(comment).lower()
        return any(
            p.lower() in text
            for p in self._patterns
        )

