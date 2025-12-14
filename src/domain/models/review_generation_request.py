"""Review Generation Request - Groups review HTML generation params."""
from dataclasses import dataclass
from typing import Dict, List, Any

@dataclass
class ReviewGenerationRequest:
    """
    Request for code review HTML generation.
    
    Uncle Bob: Groups 5 related generation parameters.
    """
    
    username: str
    categorized: Dict[str, List[Dict[str, Any]]]
    category_stats: Dict[str, Dict[str, int]]
    total_comments: int
    output_path: str
