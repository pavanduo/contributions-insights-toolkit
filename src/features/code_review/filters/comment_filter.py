"""
Generic Comment Filter - OCP Compliant. Refactored for <15 lines per method.
"""

from typing import List, Callable
from src.domain.models.comment import Comment
from src.infrastructure.interfaces.analyzer import IFilter


class CommentFilter(IFilter):
    """Generic filter - fully data-driven (OCP). All methods < 15 lines (SLAP)."""
    
    def __init__(self, name: str, patterns: List[str], extractor: Callable[[Comment], str]):
        """Initialize with configuration."""
        self._name = name
        self._patterns = patterns
        self._extractor = extractor
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """Filter using configured behavior."""
        return [c for c in comments if not self._matches(c)]
    
    def get_filter_name(self) -> str:
        """Get configured name."""
        return self._name
    
    def _matches(self, comment: Comment) -> bool:
        """Check if comment matches patterns."""
        text = self._extractor(comment).lower()
        return any(p.lower() in text for p in self._patterns)