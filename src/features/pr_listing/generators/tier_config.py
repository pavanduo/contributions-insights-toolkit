"""PR Quality Tier Configuration"""
from typing import Any

TIERS = [
    (0, 0, 'diamond', 'Diamond', '#e8f4f8', '💎', 'Perfect'),
    (1, 2, 'gold', 'Gold', '#fff8dc', '🥇', 'Excellent'),
    (3, 4, 'silver', 'Silver', '#f0f0f0', '🥈', 'Good'),
    (5, 7, 'copper', 'Copper', '#ffe4c4', '🥉', 'Average'),
    (8, 10, 'low', 'Average', '#ffebcd', '⚪', 'Average'),
    (11, 14, 'medium', 'Below Avg', '#ffd7a3', '🟡', 'Below Avg'),
    (15, 20, 'bad', 'Bad', '#ff9999', '🔴', 'Very High'),
    (21, 9999, 'worst', 'Worst', '#ff6666', '⛔', 'Extreme'),
]

def get_tier(valid_count: int) -> dict:
    """Get tier for comment count. SLAP: find then return."""
    tier_info = _find_tier_info(valid_count)
    return tier_info or _get_worst_tier()

def _sum_tiers(tier_dist, tier_names) -> Any:
    """Sum counts for given tier names."""
    return sum(tier_dist.get(name, 0) for name in tier_names)

def calculate_acceptability(tier_dist) -> Any:
    """Calculate acceptable vs unacceptable."""
    acceptable = _sum_tiers(tier_dist, ['diamond', 'gold', 'silver', 'copper'])
    unacceptable = _sum_tiers(tier_dist, ['low', 'medium', 'bad', 'worst'])
    return acceptable, unacceptable

# Private helpers

def _find_tier_info(valid_count: int) -> Any:
    """Find matching tier info."""
    for min_c, max_c, tier, label, color, emoji, desc in TIERS:
        if min_c <= valid_count <= max_c:
            return {'tier': tier, 'label': label, 'color': color, 'emoji': emoji, 'description': desc}
    return None

def _get_worst_tier() -> dict:
    """Get worst tier as fallback."""
    return {'tier': 'worst', 'label': 'Worst', 'color': '#ff6666', 'emoji': '⛔', 'description': 'Extreme'}
