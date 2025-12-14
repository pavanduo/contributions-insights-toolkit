"""Init Configuration - Value Object for toolkit initialization."""
from dataclasses import dataclass
from typing import List, Dict, Optional, Any

@dataclass
class InitConfig:
    """
    Configuration for toolkit initialization.
    
    Uncle Bob: Groups initialization params that travel together.
    Reduces init() from 7 params to 1.
    """
    
    repo: str
    period: str
    users: List[Dict[str, Any]]
    pr_comparison: List[str]
    jira_comparison: List[str]
    ranking: List[str]
    jira_url: Optional[str] = None
    
    def __post_init__(self) -> None:
        """Validate configuration."""
        if not self.repo or '/' not in self.repo:
            raise ValueError("repo must be in format 'owner/repo'")
        if not self.users:
            raise ValueError("users list cannot be empty")
