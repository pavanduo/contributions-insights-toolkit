"""Tier Classification - Core business logic for PR quality tiers."""
from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class Tier:
    """A quality tier for PR review feedback."""
    name: str
    label: str
    color: str
    emoji: str
    description: str
    min_comments: int
    max_comments: int
    is_acceptable: bool


# Business Rule: PR Quality Tiers based on valid comment count
TIERS: List[Tier] = [
    Tier('diamond', 'Diamond', '#e8f4f8', '💎', 'Perfect', 0, 0, True),
    Tier('gold', 'Gold', '#fff8dc', '🥇', 'Excellent', 1, 2, True),
    Tier('silver', 'Silver', '#f0f0f0', '🥈', 'Good', 3, 4, True),
    Tier('copper', 'Copper', '#ffe4c4', '🥉', 'Average', 5, 7, True),
    Tier('low', 'Average', '#ffebcd', '⚪', 'Average', 8, 10, False),
    Tier('medium', 'Below Avg', '#ffd7a3', '🟡', 'Below Avg', 11, 14, False),
    Tier('bad', 'Bad', '#ff9999', '🔴', 'Very High', 15, 20, False),
    Tier('worst', 'Worst', '#ff6666', '⛔', 'Extreme', 21, 9999, False),
]


def classify_pr(valid_comment_count: int) -> Tier:
    """Classify a PR into a tier based on valid comment count."""
    return _find_tier(valid_comment_count) or TIERS[-1]


def _find_tier(count: int) -> Optional[Tier]:
    """Find the tier that matches the comment count."""
    for tier in TIERS:
        if tier.min_comments <= count <= tier.max_comments:
            return tier
    return None
