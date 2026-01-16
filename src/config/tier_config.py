"""Tier configuration - < 100 lines."""
from typing import Dict, Tuple, Any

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
    """Get tier name for comment count."""
    for tier, (min_val, max_val) in TIER_RANGES.items():
        if min_val <= count <= max_val:
            return tier
    return 'WORST'

def get_tier_data(tier: str) -> Dict[str, any]:
    """Get tier data dictionary. SLAP: extract, build dict."""
    emoji, label, color, desc = TIER_METADATA[tier]
    min_val, max_val = TIER_RANGES[tier]
    return _build_tier_dict(tier, emoji, label, color, desc, min_val, max_val)

def _build_tier_dict(
    tier: str,
    emoji: str,
    label: str,
    color: str,
    desc: str,
    min_val: int,
    max_val: int
) -> Dict[str, Any]:
    """Build tier dictionary with correct key names."""
    return {
        'tier': tier,
        'emoji': emoji,
        'label': label,
        'color': color,
        'description': desc,
        'min_comments': min_val,
        'max_comments': max_val
    }

def get_tier(count: int) -> Dict[str, any]:
    """Get tier info for count."""
    tier_name = get_tier_for_count(count)
    return get_tier_data(tier_name)

def calculate_acceptability(tier_dist: Dict[str, int]) -> Tuple[int, int]:
    """Calculate acceptable and unacceptable counts."""
    acceptable = sum(tier_dist.get(t, 0) for t in ACCEPTABLE_TIERS)
    total = sum(tier_dist.values())
    return acceptable, total - acceptable

TIERS = [(min_v, max_v, name) for name, (min_v, max_v) in TIER_RANGES.items()]
