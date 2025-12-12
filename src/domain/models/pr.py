"""Domain model for Pull Request."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PullRequest:
    """
    Immutable value object representing a Pull Request.
    
    Follows Value Object pattern from DDD.
    """
    
    number: int
    title: str
    author: str
    created_at: str
    url: str
    merged_at: Optional[str] = None
    
    def is_merged(self) -> bool:
        """Check if PR is merged."""
        return self.merged_at is not None
    
    def __post_init__(self):
        """Validate required fields."""
        if self.number <= 0:
            raise ValueError(f"PR number must be positive, got {self.number}")
        if not self.title:
            raise ValueError("PR title cannot be empty")
        if not self.author:
            raise ValueError("PR author cannot be empty")

