"""PR Quality Tier Configuration"""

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
    """Get tier for comment count."""
    for min_c, max_c, tier, label, color, emoji, desc in TIERS:
        if min_c <= valid_count <= max_c:
            return {'tier': tier, 'label': label, 'color': color, 'emoji': emoji, 'description': desc}
    return {'tier': 'worst', 'label': 'Worst', 'color': '#ff6666', 'emoji': '⛔', 'description': 'Extreme'}

def calculate_acceptability(tier_dist) -> dict:
    """Calculate acceptable vs unacceptable."""
    acceptable = tier_dist.get('diamond', 0) + tier_dist.get('gold', 0) + tier_dist.get('silver', 0) + tier_dist.get('copper', 0)
    unacceptable = tier_dist.get('low', 0) + tier_dist.get('medium', 0) + tier_dist.get('bad', 0) + tier_dist.get('worst', 0)
    return acceptable, unacceptable
