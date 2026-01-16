"""PR Statistics Calculator"""
from collections import defaultdict
from typing import Any, Dict, List, Tuple
from .tier_config import get_tier, TIERS

class StatsCalculator:
    """Calculates PR breakdown statistics. All methods ≤5 lines (SLAP)."""
    
    @staticmethod
    def _is_ai_author(comment) -> Any:
        """Check if comment author is AI."""
        author = (comment.get('author', '') or comment.get('comment_author', '')).lower()
        return any(ai in author for ai in ['graphite', 'copilot'])

    @staticmethod
    def count_ai_reviews(comments) -> Any:
        """Count AI review comments."""
        return sum(1 for c in comments if StatsCalculator._is_ai_author(c))
    
    @staticmethod
    def group_by_pr(raw: List[Dict], analyzed: Dict) -> Tuple[Dict, Dict, Dict]:
        """Group comments by PR. SLAP: group all 3 sets and return."""
        return (StatsCalculator._group_comments(raw),
                StatsCalculator._group_comments(analyzed['valid']),
                StatsCalculator._group_comments(analyzed['ignored']))
    
    @staticmethod
    def _group_comments(comments: List[Dict]) -> Dict:
        """Group comments by pr_number."""
        grouped = defaultdict(list)
        for c in comments:
            if pr := c.get('pr_number'):
                grouped[pr].append(c)
        return grouped
    
    @staticmethod
    def calculate_tier_distribution(all_prs: List[int], valid_by_pr: Dict) -> Dict:
        """Calculate tier distribution. SLAP: init then count."""
        tier_dist = {t[2]: 0 for t in TIERS}
        StatsCalculator._count_pr_tiers(all_prs, valid_by_pr, tier_dist)
        return tier_dist
    
    @staticmethod
    def _count_pr_tiers(all_prs: List[int], valid_by_pr: Dict, tier_dist: Dict) -> None:
        """Count PRs by tier."""
        for pr_num in all_prs:
            tier_info = get_tier(len(valid_by_pr.get(pr_num, [])))
            tier_dist[tier_info['tier']] += 1
