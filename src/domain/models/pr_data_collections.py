"""PR Data Collections - Groups PR data for HTML generation."""
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class PRDataCollections:
    """
    Collections of PR data for breakdown generation.
    
    Uncle Bob: Groups 4 related PR data structures.
    """
    
    all_prs: List[int]
    raw_by_pr: Dict[int, int]
    valid_by_pr: Dict[int, int]
    ignored_by_pr: Dict[int, int]
