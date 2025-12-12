"""
Pattern Filter - Maximum Cohesion, SLAP compliant.

All methods directly use instance fields.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter
from src.config.filter_config import IGNORED_PATTERNS


class PatternFilter(IFilter):
    """
    Filters by pattern matching.
    
    High Cohesion: Methods directly use fields.
    SLAP: Single abstraction level per method.
    """
    
    def __init__(
        self,
        patterns: List[str] = None,
        name: str = "PatternFilter"
    ):
        """Initialize filter."""
        self._patterns = (
            patterns if patterns
            else IGNORED_PATTERNS
        )
        self._name = name
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """
        Filter patterns - uses _patterns directly.
        
        Single abstraction: list comprehension filtering.
        """
        return [
            c for c in comments
            if not self._body_has_pattern(c.body)
        ]
    
    def get_filter_name(self) -> str:
        """Get name - uses _name directly."""
        return self._name
    
    def _body_has_pattern(self, body: str) -> bool:
        """
        Check for pattern - uses _patterns.
        
        Single abstraction: pattern matching.
        """
        body_lower = body.lower()
        return any(
            p.lower() in body_lower
            for p in self._patterns
        )
