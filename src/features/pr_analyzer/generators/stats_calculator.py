"""PR Statistics Calculator - Uses domain business rules."""
from collections import defaultdict
from typing import Any, Dict, List, Tuple
from src.features.pr_analyzer.domain.tier_classifier import TIERS, classify_pr
from src.features.pr_analyzer.domain.author_rules import is_ai_author


class StatsCalculator:
    """Calculates PR statistics using domain rules. All methods ≤5 lines."""

    @staticmethod
    def count_ai_reviews(comments: List[Dict]) -> int:
        """Count AI review comments using domain rule."""
        return sum(1 for c in comments if StatsCalculator._check_ai(c))

    @staticmethod
    def _check_ai(comment: Dict) -> bool:
        """Check if comment is from AI using domain."""
        author = (comment.get('author', '') or comment.get('comment_author', '')).lower()
        return is_ai_author(author)

    @staticmethod
    def group_by_pr(raw: List[Dict], analyzed: Dict) -> Tuple[Dict, Dict, Dict]:
        """Group comments by PR."""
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
        """Calculate tier distribution using domain."""
        tier_dist = {t.name: 0 for t in TIERS}
        StatsCalculator._count_pr_tiers(all_prs, valid_by_pr, tier_dist)
        return tier_dist

    @staticmethod
    def _count_pr_tiers(all_prs: List[int], valid_by_pr: Dict, tier_dist: Dict) -> None:
        """Count PRs by tier using domain classifier."""
        for pr_num in all_prs:
            tier = classify_pr(len(valid_by_pr.get(pr_num, [])))
            tier_dist[tier.name] += 1
