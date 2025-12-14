"""
Metrics Calculator - Refactored for <15 lines per method
"""

from typing import Dict, List

class MetricsCalculator:
    """Calculates metrics. All methods ≤5 lines (SLAP)."""
    
    @staticmethod
    def calculate(comments: List[Dict], pr_count: int) -> Dict:
        """Calculate comprehensive metrics. SLAP: 3 metric types."""
        metrics = MetricsCalculator._basic_metrics(comments, pr_count)
        metrics.update(MetricsCalculator._author_metrics(comments))
        metrics.update(MetricsCalculator._pr_metrics(comments))
        return metrics
    
    @staticmethod
    def _basic_metrics(comments: List[Dict], pr_count: int) -> Dict:
        """Calculate basic metrics. SLAP: count then build dict."""
        total = len(comments)
        avg = round(total / pr_count, 2) if pr_count > 0 else 0
        return {'total': total, 'pr_count': pr_count, 'avg_per_pr': avg}
    
    @staticmethod
    def _author_metrics(comments: List[Dict]) -> Dict:
        """Calculate author distribution. SLAP: count then build dict."""
        author_counts = MetricsCalculator._count_by_author(comments)
        return MetricsCalculator._build_author_dict(author_counts)
    
    @staticmethod
    def _count_by_author(comments: List[Dict]) -> Dict:
        """Count comments by author."""
        author_counts = {}
        for comment in comments:
            author = comment.get('author') or comment.get('comment_author', 'Unknown')
            author_counts[author] = author_counts.get(author, 0) + 1
        return author_counts
    
    @staticmethod
    def _build_author_dict(author_counts: Dict) -> Dict:
        """Build author metrics dict."""
        top_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        return {'unique_authors': len(author_counts), 'top_authors': top_authors}
    
    @staticmethod
    def _pr_metrics(comments: List[Dict]) -> Dict:
        """Calculate PR distribution. SLAP: count then build metrics."""
        pr_counts = MetricsCalculator._count_by_pr(comments)
        return MetricsCalculator._build_pr_metrics(pr_counts)
    
    @staticmethod
    def _count_by_pr(comments: List[Dict]) -> Dict:
        """Count comments by PR. SLAP: init, loop, return."""
        pr_counts = {}
        MetricsCalculator._accumulate_pr_counts(comments, pr_counts)
        return pr_counts
    
    @staticmethod
    def _accumulate_pr_counts(comments: List[Dict], pr_counts: Dict) -> None:
        """Accumulate PR counts from comments."""
        for comment in comments:
            if pr_num := comment.get('pr_number'):
                pr_counts[pr_num] = pr_counts.get(pr_num, 0) + 1
    
    @staticmethod
    def _build_pr_metrics(pr_counts: Dict) -> Dict:
        """Build metrics from PR counts. SLAP: init, add stats."""
        metrics = {'prs_with_comments': len(pr_counts)}
        MetricsCalculator._add_pr_stats(pr_counts, metrics)
        return metrics
    
    @staticmethod
    def _add_pr_stats(pr_counts: Dict, metrics: Dict) -> None:
        """Add min/max stats to metrics."""
        if pr_counts:
            metrics['max_comments_per_pr'] = max(pr_counts.values())
            metrics['min_comments_per_pr'] = min(pr_counts.values())
    
    @staticmethod
    def calculate_quality_score(valid_count: int, ignored_count: int) -> Dict:
        """Calculate quality score. SLAP: compute then build dict."""
        total, valid_pct, ignored_pct = MetricsCalculator._compute_percentages(valid_count, ignored_count)
        return MetricsCalculator._build_quality_dict(valid_count, ignored_count, total, valid_pct, ignored_pct)
    
    @staticmethod
    def _compute_percentages(valid_count: int, ignored_count: int) -> tuple:
        """Compute total and percentages."""
        total = valid_count + ignored_count
        valid_pct = round((valid_count / total * 100), 1) if total > 0 else 0
        ignored_pct = round((ignored_count / total * 100), 1) if total > 0 else 0
        return total, valid_pct, ignored_pct
    
    @staticmethod
    def _build_quality_dict(valid_count: int, ignored_count: int, total: int, valid_pct: float, ignored_pct: float) -> Dict:
        """Build quality metrics dict."""
        return {
            'valid_count': valid_count, 'ignored_count': ignored_count, 'total_count': total,
            'valid_percentage': valid_pct, 'ignored_percentage': ignored_pct
        }
