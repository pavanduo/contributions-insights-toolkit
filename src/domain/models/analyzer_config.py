"""Analyzer Configuration - Groups analyzer initialization params."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional

@dataclass
class AnalyzerConfig:
    """
    Configuration for CommentAnalyzer initialization.
    
    Uncle Bob: Groups 4 related initialization parameters.
    Reduces __init__ from 4 params to 1.
    """
    
    ignored_authors: List[str] = field(default_factory=list)
    ignored_patterns: List[str] = field(default_factory=list)
    category_definitions: Dict = field(default_factory=dict)
    filter_ai_reviewers: bool = False
