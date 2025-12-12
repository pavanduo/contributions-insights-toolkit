"""
Bot Filter - Maximum Cohesion, SLAP compliant.

All methods directly use instance fields.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter
from src.config.filter_config import BOT_AUTHORS


class BotFilter(IFilter):
    """
    Filters bot comments.
    
    High Cohesion: Methods directly use fields.
    SLAP: Single abstraction level per method.
    """
    
    def __init__(
        self,
        bot_authors: List[str] = None,
        name: str = "BotFilter"
    ):
        """Initialize filter."""
        self._bot_authors = (
            bot_authors if bot_authors
            else BOT_AUTHORS
        )
        self._name = name
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """
        Filter out bots - uses _bot_authors directly.
        
        Single abstraction: list comprehension filtering.
        """
        return [
            c for c in comments
            if not self._is_bot_author(c.author)
        ]
    
    def get_filter_name(self) -> str:
        """Get name - uses _name directly."""
        return self._name
    
    def _is_bot_author(self, author: str) -> bool:
        """
        Check if author is bot - uses _bot_authors.
        
        Single abstraction: pattern matching.
        """
        author_lower = author.lower()
        return any(
            bot.lower() in author_lower
            for bot in self._bot_authors
        )
