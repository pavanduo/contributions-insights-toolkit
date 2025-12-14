"""Orchestrator Configuration - Groups initialization dependencies."""
from dataclasses import dataclass, field
from typing import Optional, Any

@dataclass
class OrchestratorConfig:
    """
    Configuration for Orchestrator initialization.
    
    Uncle Bob: Groups related initialization parameters (dependencies + paths).
    Reduces Orchestrator.__init__ from 9 params to 2.
    """
    
    repo: str
    data_dir: str = 'data'
    output_dir: str = 'output'
    
    # Optional dependency injections
    fetcher: Optional[Any] = None
    analyzer: Optional[Any] = None
    pr_gen: Optional[Any] = None
    review_gen: Optional[Any] = None
    comparison_gen: Optional[Any] = None
    home_gen: Optional[Any] = None
    
    def __post_init__(self) -> None:
        """Validate configuration."""
        if not self.repo or '/' not in self.repo:
            raise ValueError("repo must be in format 'owner/repo'")
