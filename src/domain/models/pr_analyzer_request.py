"""PR Analyzer Request - Groups PR analysis generation params."""
from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class PRAnalyzerRequest:
    """
    Request for PR analysis generation.
    
    Uncle Bob: Groups 5 params that travel together.
    """
    
    username: str
    raw_comments: List[Dict]
    analyzed_data: Dict
    output_path: str
    pr_list: Optional[List[Dict]] = None  # Full PR list (includes PRs with 0 comments)
