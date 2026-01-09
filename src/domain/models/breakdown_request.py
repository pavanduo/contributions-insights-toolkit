"""Breakdown Request - Groups PR breakdown generation params."""
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class BreakdownRequest:
    """
    Request for PR breakdown generation.
    
    Uncle Bob: Groups 5 params that travel together.
    """
    
    username: str
    raw_comments: List[Dict]
    analyzed_data: Dict
    output_path: str
    pr_list: Optional[List[Dict]] = None  # Full PR list (includes PRs with 0 comments)
