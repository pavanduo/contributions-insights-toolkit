"""
Fetcher interface (Dependency Inversion Principle).

Defines abstract contract for data fetchers.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.models.pr import PullRequest
from src.domain.models.comment import Comment


class IFetcher(ABC):
    """
    Abstract base class for data fetchers.
    
    Implements Interface Segregation Principle - clients depend only
    on methods they use.
    """
    
    @abstractmethod
    def fetch_prs(
        self,
        username: str,
        since: Optional[str] = None,
        until: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[PullRequest]:
        """
        Fetch pull requests for a user.
        
        Args:
            username: GitHub username
            since: Start date (YYYY-MM-DD)
            until: End date (YYYY-MM-DD)
            limit: Maximum number of PRs to fetch
            
        Returns:
            List of PullRequest objects
            
        Raises:
            FetchError: If fetching fails
        """
        pass
    
    @abstractmethod
    def fetch_comments(self, pr_number: int) -> List[Comment]:
        """
        Fetch all comments for a specific PR.
        
        Args:
            pr_number: PR number
            
        Returns:
            List of Comment objects
            
        Raises:
            FetchError: If fetching fails
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the fetcher is available and configured.
        
        Returns:
            True if fetcher can be used, False otherwise
        """
        pass

