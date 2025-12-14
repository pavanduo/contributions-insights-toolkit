"""PR Statistics Calculator"""
from collections import defaultdict
from typing import Dict, List, Tuple
from .tier_config import get_tier

class StatsCalculator:
    """Calculates PR breakdown statistics. All methods ≤5 lines (SLAP)."""
    
    @staticmethod
    def count_ai_reviews(comments: List[Dict]) -> int:
        """Count AI review comments."""
        return sum(1 for c in comments if any(ai in (c.get('author', '') or c.get('comment_author', '')).lower() for ai in ['graphite', 'copilot']))
    
    @staticmethod
    def group_by_pr(raw: List[Dict], analyzed: Dict) -> Tuple[Dict, Dict, Dict]:
        """Group comments by PR. SLAP: group 3 comment sets."""
        raw_by_pr = StatsCalculator._group_comments(raw)
        valid_by_pr = StatsCalculator._group_comments(analyzed['valid'])
        ignored_by_pr = StatsCalculator._group_comments(analyzed['ignored'])
        return raw_by_pr, valid_by_pr, ignored_by_pr
    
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
        """Calculate tier distribution."""
        tier_dist = {t[2]: 0 for t in __import__('tier_config', fromlist=['TIERS']).TIERS}
        for pr_num in all_prs:
            tier_info = get_tier(len(valid_by_pr.get(pr_num, [])))
            tier_dist[tier_info['tier']] += 1
        return tier_dist
