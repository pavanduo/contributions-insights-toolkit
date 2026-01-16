"""Pattern Filter - Filters comments matching patterns."""

from typing import List
from src.domain.models.comment import Comment
from src.infrastructure.interfaces.analyzer import IFilter
from src.infrastructure.config.filter_config import IGNORED_PATTERNS


class PatternFilter(IFilter):
    """Filters pattern comments. All methods ≤5 lines."""
    
    def __init__(self, patterns: List[str] = None, name: str = "PatternFilter"):
        """Initialize filter."""
        self._patterns = patterns if patterns else IGNORED_PATTERNS
        self._name = name
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """Filter out pattern matches."""
        return [c for c in comments if not self._matches_pattern(c.body)]
    
    def get_filter_name(self) -> str:
        """Get name."""
        return self._name
    
    # Private helper
    
    def _matches_pattern(self, body: str) -> bool:
        """Check if body matches pattern."""
        body_lower = body.lower()
        return any(pattern.lower() in body_lower for pattern in self._patterns)
