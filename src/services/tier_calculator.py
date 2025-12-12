"""
Tier Calculator - Maximum Cohesion, SLAP compliant.

All methods work with instance state.
"""

from src.domain.models.quality_tier import QualityTier, TierLevel
from src.config.tier_config import get_tier_for_count, get_tier_data


class TierCalculator:
    """
    Calculates PR quality tiers with caching.
    
    High Cohesion: All methods use/modify cache.
    SLAP: Single abstraction per method.
    """
    
    def __init__(self):
        """Initialize with empty cache."""
        self._tier_cache = {}
    
    def calculate_tier(self, count: int) -> QualityTier:
        """Calculate tier - uses cache."""
        if count < 0:
            raise ValueError(f"Count cannot be negative: {count}")
        
        tier_name = get_tier_for_count(count)
        
        if tier_name not in self._tier_cache:
            self._tier_cache[tier_name] = self._create_tier(tier_name)
        
        return self._tier_cache[tier_name]
    
    def _create_tier(self, tier_name: str) -> QualityTier:
        """Create tier object."""
        data = get_tier_data(tier_name)
        return QualityTier(
            level=TierLevel[tier_name],
            label=data['label'],
            emoji=data['emoji'],
            color=data['color'],
            description=data['description'],
            min_comments=data['min_comments'],
            max_comments=data['max_comments'],
        )
