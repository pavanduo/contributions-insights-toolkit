"""Bot Filter - Maximum Cohesion, SLAP compliant."""

from typing import List
from src.domain.models.comment import Comment
from src.infrastructure.interfaces.analyzer import IFilter
from src.infrastructure.config.filter_config import BOT_AUTHORS


class BotFilter(IFilter):
    """Filters bot comments. All methods ≤5 lines."""
    
    def __init__(self, bot_authors: List[str] = None, name: str = "BotFilter"):
        """Initialize filter."""
        self._bot_authors = bot_authors if bot_authors else BOT_AUTHORS
        self._name = name
    
    def filter(self, comments: List[Comment]) -> List[Comment]:
        """Filter out bots."""
        return [c for c in comments if not self._is_bot_author(c.author)]
    
    def get_filter_name(self) -> str:
        """Get name."""
        return self._name
    
    # Private helper
    
    def _is_bot_author(self, author: str) -> bool:
        """Check if author is bot."""
        author_lower = author.lower()
        return any(bot.lower() in author_lower for bot in self._bot_authors)
