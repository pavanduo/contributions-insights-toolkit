"""Comment Analyzer - Refactored for <15 lines per method."""

from typing import Any, Dict, List
from src.domain.models.analyzer_config import AnalyzerConfig
from src.features.code_review.analyzers.comment_filter import CommentFilter
from src.features.code_review.analyzers.filter_factory import create_default_filter
from src.features.code_review.analyzers.comment_categorizer import CommentCategorizer
from src.features.code_review.analyzers.metrics_calculator import MetricsCalculator


class CommentAnalyzer:
    """Analyzes comments with quality-based filtering."""

    def __init__(self, config: AnalyzerConfig = None):
        """Initialize analyzer with optional config."""
        self._create_components(config)

    def analyze_comments(self, comments: List[Dict], pr_count: int = 0) -> Dict:
        """Analyze comments: filter, categorize, calc metrics."""
        filtered, categorized, metrics = self._process(comments, pr_count)
        return self._build_result(filtered, categorized, metrics)

    def _process(self, comments: List[Dict], pr_count: int) -> Any:
        """Process comments through pipeline."""
        filtered = self.filter.filter_comments(comments)
        categorized = self.categorizer.categorize_all(filtered['valid'])
        metrics = self.metrics_calc.calculate(filtered['valid'], pr_count)
        return filtered, categorized, metrics

    def _build_result(self, filtered: Dict, cat: Dict, metrics: Dict) -> Dict:
        """Build analysis result dict."""
        return {'valid': filtered['valid'], 'ignored': filtered['ignored'],
                'categorized': cat, 'stats': metrics}

    def _create_components(self, config: AnalyzerConfig = None) -> None:
        """Create filter, categorizer, metrics components."""
        self.filter = self._make_filter(config)
        self.categorizer = CommentCategorizer(config.category_definitions if config else {})
        self.metrics_calc = MetricsCalculator()

    def _make_filter(self, config: AnalyzerConfig = None) -> CommentFilter:
        """Create the comment filter."""
        if config and config.ignored_authors:
            return self._legacy_filter(config)
        return create_default_filter()

    def _legacy_filter(self, config: AnalyzerConfig) -> CommentFilter:
        """Create filter from legacy config."""
        from src.features.code_review.analyzers.filter_factory import _build_config
        cfg = _build_config()
        cfg['ignored_authors'] = config.ignored_authors
        cfg['ignored_patterns'] = config.ignored_patterns
        return CommentFilter(cfg)
