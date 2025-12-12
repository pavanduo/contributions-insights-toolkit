"""
Bot Filter implementation.

Filters out comments from bots following Chain of Responsibility pattern.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter
from src.config.constants import FilterPatterns


class BotFilter(IFilter):
    """
    Filters out bot comments.
    
    Follows Single Responsibility Principle - only filters bots.
    Part of Chain of Responsibility pattern.
    """
    
    def __init__(self, bot_authors: List[str] = None):
        """
        Initialize bot filter.
        
        Args:
            bot_authors: List of bot author names (optional, uses defaults)
        """
        self._bot_authors = (
            bot_authors if bot_authors is not None 
            else FilterPatterns.BOT_AUTHORS
        )
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """
        Filter out comments from bots.
        
        Args:
            comments: List of all comments
            
        Returns:
            List of comments with bot comments removed
        """
        return [
            comment for comment in comments
            if not self._is_bot_comment(comment)
        ]
    
    def get_filter_name(self) -> str:
        """Get filter name for logging/debugging."""
        return "BotFilter"
    
    def _is_bot_comment(self, comment: Comment) -> bool:
        """
        Check if comment is from a bot.
        
        Small, focused private method (Clean Code principle).
        """
        author_lower = comment.author.lower()
        return any(
            bot.lower() in author_lower
            for bot in self._bot_authors
        )

