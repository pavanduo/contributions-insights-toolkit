"""Domain model for PR Comment - SLAP compliant."""

from dataclasses import dataclass
from enum import Enum
from typing import List


class CommentType(Enum):
    """Type of comment."""
    REVIEW = "review"
    INLINE = "inline"
    GENERAL = "general"


# Data separated from logic (SLAP)
BOT_INDICATORS: List[str] = ['bot', '[bot]', 'jenkins', 'wiz']
AI_INDICATORS: List[str] = ['graphite', 'copilot']


@dataclass(frozen=True)
class Comment:
    """
    Immutable value object for PR comment.
    
    SLAP: All methods at same abstraction level.
    High Cohesion: All methods use instance fields.
    """
    
    id: str
    author: str
    body: str
    created_at: str
    pr_number: int
    comment_type: CommentType
    
    def is_from_bot(self) -> bool:
        """Check if from bot - single abstraction."""
        return self._matches_patterns(BOT_INDICATORS)
    
    def is_from_ai(self) -> bool:
        """Check if from AI - single abstraction."""
        return self._matches_patterns(AI_INDICATORS)
    
    def is_empty(self) -> bool:
        """Check if body is empty."""
        return not self.body or not self.body.strip()
    
    def _matches_patterns(self, patterns: List[str]) -> bool:
        """
        Check if author matches any pattern.
        
        Single level: pattern matching only.
        """
        author_lower = self.author.lower()
        return any(p in author_lower for p in patterns)
    
    def __post_init__(self) -> None:
        """Validate fields."""
        self._validate_id()
        self._validate_author()
        self._validate_pr_number()
    
    def _validate_id(self) -> None:
        """Validate ID field."""
        if not self.id:
            raise ValueError("Comment ID cannot be empty")
    
    def _validate_author(self) -> None:
        """Validate author field."""
        if not self.author:
            raise ValueError("Comment author cannot be empty")
    
    def _validate_pr_number(self) -> None:
        """Validate PR number field."""
        if self.pr_number <= 0:
            raise ValueError(
                f"PR number must be positive, got {self.pr_number}"
            )
