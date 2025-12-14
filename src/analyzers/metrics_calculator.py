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
        """Calculate basic metrics."""
        total = len(comments)
        return {
            'total': total,
            'pr_count': pr_count,
            'avg_per_pr': round(total / pr_count, 2) if pr_count > 0 else 0
        }
    
    @staticmethod
    def _author_metrics(comments: List[Dict]) -> Dict:
        """Calculate author distribution."""
        author_counts = {}
        for comment in comments:
            author = comment.get('author') or comment.get('comment_author', 'Unknown')
            author_counts[author] = author_counts.get(author, 0) + 1
        
        return {
            'unique_authors': len(author_counts),
            'top_authors': sorted(author_counts.items(), key=lambda author_count: author_count[1], reverse=True)[:10]
        }
    
    @staticmethod
    def _pr_metrics(comments: List[Dict]) -> Dict:
        """Calculate PR distribution. SLAP: count then build metrics."""
        pr_counts = MetricsCalculator._count_by_pr(comments)
        return MetricsCalculator._build_pr_metrics(pr_counts)
    
    @staticmethod
    def _count_by_pr(comments: List[Dict]) -> Dict:
        """Count comments by PR number."""
        pr_counts = {}
        for comment in comments:
            if pr_num := comment.get('pr_number'):
                pr_counts[pr_num] = pr_counts.get(pr_num, 0) + 1
        return pr_counts
    
    @staticmethod
    def _build_pr_metrics(pr_counts: Dict) -> Dict:
        """Build metrics from PR counts."""
        metrics = {'prs_with_comments': len(pr_counts)}
        if pr_counts:
            metrics['max_comments_per_pr'] = max(pr_counts.values())
            metrics['min_comments_per_pr'] = min(pr_counts.values())
        return metrics
    
    @staticmethod
    def calculate_quality_score(valid_count: int, ignored_count: int) -> Dict:
        """Calculate quality score metrics."""
        total = valid_count + ignored_count
        valid_pct = round((valid_count / total * 100), 1) if total > 0 else 0
        ignored_pct = round((ignored_count / total * 100), 1) if total > 0 else 0
        
        return {
            'valid_count': valid_count,
            'ignored_count': ignored_count,
            'total_count': total,
            'valid_percentage': valid_pct,
            'ignored_percentage': ignored_pct
        }
