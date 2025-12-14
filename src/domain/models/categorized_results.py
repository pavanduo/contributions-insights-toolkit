"""Categorized Results - Groups categorization output."""
from dataclasses import dataclass
from typing import Dict, List, Any

@dataclass
class CategorizedResults:
    """
    Results from categorization.
    
    Uncle Bob: Groups categorized data + stats.
    """
    
    categorized: Dict[str, List[Dict[str, Any]]]
    category_stats: Dict[str, Dict[str, int]]
    total_comments: int
