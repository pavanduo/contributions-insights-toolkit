"""Domain model for PR Comment."""

from dataclasses import dataclass
from enum import Enum


class CommentType(Enum):
    """Type of comment."""
    REVIEW = "review"
    INLINE = "inline"
    GENERAL = "general"


@dataclass(frozen=True)
class Comment:
    """
    Immutable value object representing a PR comment.
    
    Follows Value Object pattern from DDD.
    """
    
    id: str
    author: str
    body: str
    created_at: str
    pr_number: int
    comment_type: CommentType
    
    def is_from_bot(self) -> bool:
        """Check if comment is from a bot (by naming convention)."""
        bot_indicators = ['bot', '[bot]', 'jenkins', 'wiz']
        author_lower = self.author.lower()
        return any(indicator in author_lower for indicator in bot_indicators)
    
    def is_from_ai(self) -> bool:
        """Check if comment is from AI reviewer."""
        ai_names = ['graphite', 'copilot']
        author_lower = self.author.lower()
        return any(ai in author_lower for ai in ai_names)
    
    def is_empty(self) -> bool:
        """Check if comment body is effectively empty."""
        return not self.body or not self.body.strip()
    
    def __post_init__(self):
        """Validate required fields."""
        if not self.id:
            raise ValueError("Comment ID cannot be empty")
        if not self.author:
            raise ValueError("Comment author cannot be empty")
        if self.pr_number <= 0:
            raise ValueError(f"PR number must be positive, got {self.pr_number}")

