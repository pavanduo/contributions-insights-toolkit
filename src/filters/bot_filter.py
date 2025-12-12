"""
Bot Filter - < 100 lines, methods < 15 lines.

Filters comments from bots.
"""

from typing import List
from src.domain.models.comment import Comment
from src.interfaces.analyzer import IFilter
from src.config.filter_config import BOT_AUTHORS


class BotFilter(IFilter):
    """
    Filters bot comments.
    
    SRP: Only filters bots.
    """
    
    def __init__(self, bot_authors: List[str] = None):
        """Initialize with bot list."""
        self._bot_authors = (
            bot_authors if bot_authors
            else BOT_AUTHORS
        )
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """Filter out bot comments."""
        return [
            c for c in comments
            if not self._is_bot(c)
        ]
    
    def get_filter_name(self) -> str:
        """Get filter name."""
        return "BotFilter"
    
    def _is_bot(self, comment: Comment) -> bool:
        """Check if comment is from bot."""
        author = comment.author.lower()
        return any(
            bot.lower() in author
            for bot in self._bot_authors
        )
