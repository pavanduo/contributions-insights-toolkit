"""HTML Builder Context - Groups all HTML generation data."""
from dataclasses import dataclass
from typing import Dict, List, Any
from pathlib import Path

@dataclass
class HTMLBuilderContext:
    """
    Context for HTML builder containing all generation data.
    
    Uncle Bob: Groups 11 related parameters into cohesive object.
    Reduces build() from 11 params to 1 (self + context).
    """
    
    # Identity
    username: str
    
    # PR data
    analyzed_data: Dict[str, Any]
    all_prs: List[int]
    raw_comments: List[Dict]
    raw_by_pr: Dict[int, List]
    valid_by_pr: Dict[int, List]
    ignored_by_pr: Dict[int, List]
    
    # Statistics
    ai_count: int
    tier_dist: Dict[str, int]
    acceptable: int
    unacceptable: int
    
    # Optional PR list with titles/URLs (for PRs with 0 comments)
    pr_list: List[Dict] = None