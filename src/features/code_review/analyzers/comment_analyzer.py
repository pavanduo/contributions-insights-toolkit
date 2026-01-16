"""
Comment Analyzer - Refactored for <15 lines per method
"""

from typing import Any, Dict, List, Optional
from src.domain.models.analyzer_config import AnalyzerConfig
from src.features.code_review.analyzers.comment_filter import CommentFilter
from src.features.code_review.analyzers.comment_categorizer import CommentCategorizer
from src.features.code_review.analyzers.metrics_calculator import MetricsCalculator


class CommentAnalyzer:
    """Analyzes comments. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, config: AnalyzerConfig = None):
        """Initialize analyzer. Uncle Bob: config object reduces 4 params to 1."""
        cfg = config or AnalyzerConfig()
        self._create_components(cfg)
    
    def analyze_comments(self, comments: List[Dict], pr_count: int = 0) -> Dict:
        """Analyze comments. SLAP: filter, categorize, calc metrics, build result."""
        filtered, categorized, metrics = self._process_comments(comments, pr_count)
        return self._build_result(filtered, categorized, metrics)
    
    def _process_comments(self, comments: List[Dict], pr_count: int) -> Any:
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
    
    def _create_components(self, config: AnalyzerConfig) -> None:
        """Create filter, categorizer, metrics. Uncle Bob: config object."""
        self.filter = CommentFilter(config.ignored_authors, config.ignored_patterns, config.filter_ai_reviewers)
        self.categorizer = CommentCategorizer(config.category_definitions)
        self.metrics_calc = MetricsCalculator()
