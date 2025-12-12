"""
Metrics Calculator

Calculates statistics and metrics from comment data.
Focused on metrics calculation only (SRP).
"""

from typing import Dict, List


class MetricsCalculator:
    """Calculates metrics from comment data."""
    
    @staticmethod
    def calculate(comments: List[Dict], pr_count: int) -> Dict:
        """
        Calculate comprehensive metrics.
        
        Args:
            comments: List of comments
            pr_count: Number of PRs
            
        Returns:
            Dict with all metrics
        """
        total = len(comments)
        
        # Basic counts
        metrics = {
            'total': total,
            'pr_count': pr_count,
            'avg_per_pr': round(total / pr_count, 2) if pr_count > 0 else 0
        }
        
        # Author distribution
        author_counts = {}
        for comment in comments:
            author = comment.get('author') or comment.get('comment_author', 'Unknown')
            author_counts[author] = author_counts.get(author, 0) + 1
        
        metrics['unique_authors'] = len(author_counts)
        metrics['top_authors'] = sorted(
            author_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # PR distribution
        pr_counts = {}
        for comment in comments:
            pr_num = comment.get('pr_number')
            if pr_num:
                pr_counts[pr_num] = pr_counts.get(pr_num, 0) + 1
        
        metrics['prs_with_comments'] = len(pr_counts)
        
        if pr_counts:
            metrics['max_comments_per_pr'] = max(pr_counts.values())
            metrics['min_comments_per_pr'] = min(pr_counts.values())
        
        return metrics
    
    @staticmethod
    def calculate_quality_score(valid_count: int, ignored_count: int) -> Dict:
        """
        Calculate quality score metrics.
        
        Returns:
            Dict with quality metrics
        """
        total = valid_count + ignored_count
        
        return {
            'valid_count': valid_count,
            'ignored_count': ignored_count,
            'total_count': total,
            'valid_percentage': round((valid_count / total * 100), 1) if total > 0 else 0,
            'ignored_percentage': round((ignored_count / total * 100), 1) if total > 0 else 0
        }
