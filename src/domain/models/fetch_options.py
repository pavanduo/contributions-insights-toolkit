"""Fetch Options - Configuration for PR fetching."""
from dataclasses import dataclass
from typing import Optional

@dataclass
class FetchOptions:
    """
    Options for fetching PRs from GitHub.
    
    Uncle Bob principle: Related data travels together.
    Reduces fetch_user_prs from 5 params to 2.
    """
    
    since_date: Optional[str] = None
    from_pr: Optional[int] = None
    to_pr: Optional[int] = None
    limit: int = 200
    
    def __post_init__(self) -> None:
        """Validate fetch options."""
        if self.from_pr and self.to_pr and self.from_pr > self.to_pr:
            raise ValueError("from_pr must be <= to_pr")
        if self.limit <= 0:
            raise ValueError("limit must be positive")
    
    @classmethod
    def with_date_range(cls, since_date: str, limit: int = 200) -> 'FetchOptions':
        """Create options for date-based fetching."""
        return cls(since_date=since_date, limit=limit)
    
    @classmethod
    def with_pr_range(cls, from_pr: int, to_pr: int) -> 'FetchOptions':
        """Create options for PR number range."""
        return cls(from_pr=from_pr, to_pr=to_pr)
