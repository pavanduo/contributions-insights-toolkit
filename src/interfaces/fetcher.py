"""Fetcher interface (DIP) - All methods ≤ 15 lines"""
from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.models.pr import PullRequest
from src.domain.models.comment import Comment
from src.domain.models.fetch_options import FetchOptions


class IFetcher(ABC):
    """Abstract base class for data fetchers."""
    
    @abstractmethod
    def fetch_prs(self, username: str, options: FetchOptions = None) -> List[PullRequest]:
        """Fetch pull requests. Uncle Bob: options object groups 3 params."""
        pass
    
    @abstractmethod
    def fetch_comments(self, pr_number: int) -> List[Comment]:
        """Fetch comments for a pull request."""
        pass
    
    @abstractmethod
    def fetch_reviews(self, pr_number: int) -> List[dict]:
        """Fetch review comments for a pull request."""
        pass
