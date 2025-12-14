"""Breakdown Request - Groups PR breakdown generation params."""
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class BreakdownRequest:
    """
    Request for PR breakdown generation.
    
    Uncle Bob: Groups 4 params that travel together.
    """
    
    username: str
    raw_comments: List[Dict]
    analyzed_data: Dict
    output_path: str
