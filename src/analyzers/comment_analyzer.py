"""
Comment Analyzer - Refactored for <15 lines per method
"""

from typing import Dict, List, Optional
from src.analyzers.comment_filter import CommentFilter
from src.analyzers.comment_categorizer import CommentCategorizer
from src.analyzers.metrics_calculator import MetricsCalculator


class CommentAnalyzer:
    """Analyzes comments. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, ignored_authors: List[str] = None, ignored_patterns: List[str] = None, 
                 category_definitions: Dict = None, filter_ai_reviewers: bool = False):
        """Initialize analyzer. SLAP: create components."""
        self._create_components(ignored_authors, ignored_patterns, category_definitions, filter_ai_reviewers)
    
    def analyze_comments(self, comments: List[Dict], pr_count: int = 0) -> Dict:
        """Analyze comments. SLAP: filter, categorize, calc metrics, build result."""
        filtered, categorized, metrics = self._process_comments(comments, pr_count)
        return self._build_result(filtered, categorized, metrics)
    
    def _process_comments(self, comments: List[Dict], pr_count: int):
        """Process comments through filter, categorizer, metrics."""
        filtered = self.filter.filter_comments(comments)
        categorized = self.categorizer.categorize_all(filtered['valid'])
        metrics = self.metrics_calc.calculate(filtered['valid'], pr_count)
        return filtered, categorized, metrics
    
    def _build_result(self, filtered: Dict, categorized: Dict, metrics: Dict) -> Dict:
        """Build analysis result dict."""
        return {
            'valid': filtered['valid'], 'ignored': filtered['ignored'],
            'categorized': categorized, 'stats': metrics
        }
    
    # Private helper
    
    def _create_components(self, ignored_authors: Optional[List[str]], ignored_patterns: Optional[List[str]], category_definitions: Optional[Dict], filter_ai: bool) -> None:
        """Create filter, categorizer, and metrics calculator."""
        self.filter = CommentFilter(ignored_authors, ignored_patterns, filter_ai)
        self.categorizer = CommentCategorizer(category_definitions or {})
        self.metrics_calc = MetricsCalculator()
