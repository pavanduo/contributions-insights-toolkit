"""Tier configuration - < 100 lines."""

from typing import Dict, Tuple


# Tier boundaries: (min, max)
TIER_RANGES: Dict[str, Tuple[int, int]] = {
    'DIAMOND': (0, 0),
    'GOLD': (1, 2),
    'SILVER': (3, 4),
    'COPPER': (5, 7),
    'AVERAGE': (8, 10),
    'BELOW_AVG': (11, 14),
    'BAD': (15, 20),
    'WORST': (21, 999_999),
}

# Tier metadata: (emoji, label, color, description)
TIER_METADATA: Dict[str, Tuple[str, str, str, str]] = {
    'DIAMOND': ('💎', 'Diamond', '#e8f4f8', 'Perfect'),
    'GOLD': ('🥇', 'Gold', '#fff8dc', 'Excellent'),
    'SILVER': ('🥈', 'Silver', '#f0f0f0', 'Good'),
    'COPPER': ('🥉', 'Copper', '#ffe4c4', 'Acceptable'),
    'AVERAGE': ('📊', 'Average', '#ffebcd', 'Average'),
    'BELOW_AVG': ('⚠️', 'Below Avg', '#ffd7a3', 'Below Average'),
    'BAD': ('⛔', 'Bad', '#ff9999', 'Very High'),
    'WORST': ('🚨', 'Worst', '#ff6666', 'Extreme'),
}

# Tiers considered acceptable (0-7 comments)
ACCEPTABLE_TIERS = ['DIAMOND', 'GOLD', 'SILVER', 'COPPER']


def get_tier_for_count(count: int) -> str:
    """
    Get tier name for comment count.
    
    Small, focused function < 15 lines.
    """
    for tier, (min_val, max_val) in TIER_RANGES.items():
        if min_val <= count <= max_val:
            return tier
    return 'WORST'


def get_tier_data(tier: str) -> Dict[str, any]:
    """Get tier data dictionary < 15 lines."""
    emoji, label, color, desc = TIER_METADATA[tier]
    min_val, max_val = TIER_RANGES[tier]
    return {
        'tier': tier,
        'emoji': emoji,
        'label': label,
        'color': color,
        'description': desc,
        'min_comments': min_val,
        'max_comments': max_val,
    }


def is_acceptable_tier(tier: str) -> bool:
    """Check if tier is acceptable quality."""
    return tier in ACCEPTABLE_TIERS
