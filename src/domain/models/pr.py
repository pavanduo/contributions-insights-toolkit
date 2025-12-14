"""Domain model for Pull Request."""
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class PullRequest:
    """Immutable value object representing a Pull Request."""
    
    number: int
    title: str
    author: str
    created_at: str
    url: str
    merged_at: Optional[str] = None
    
    def is_merged(self) -> bool:
        """Check if PR is merged."""
        return self.merged_at is not None
    
    def __post_init__(self) -> None:
        """Validate required fields. SLAP: validate all 3 fields."""
        self._validate_number()
        self._validate_title()
        self._validate_author()
    
    def _validate_number(self) -> None:
        """Validate PR number is positive."""
        if self.number <= 0:
            raise ValueError(f"PR number must be positive, got {self.number}")
    
    def _validate_title(self) -> None:
        """Validate PR title not empty."""
        if not self.title:
            raise ValueError("PR title cannot be empty")
    
    def _validate_author(self) -> None:
        """Validate PR author not empty."""
        if not self.author:
            raise ValueError("PR author cannot be empty")
