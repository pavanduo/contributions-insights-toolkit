"""
Tier Calculator - Maximum Cohesion, SLAP compliant.

All methods work with instance state.
"""

from typing import Dict, Any
from src.domain.models.quality_tier import QualityTier, TierLevel
from src.infrastructure.config.tier_config import get_tier_for_count, get_tier_data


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
        """Calculate tier. SLAP: validate, get name, cache lookup."""
        self._validate_count(count)
        tier_name = get_tier_for_count(count)
        return self._get_or_create_tier(tier_name)
    
    def _validate_count(self, count: int) -> None:
        """Validate count is non-negative."""
        if count < 0:
            raise ValueError(f"Count cannot be negative: {count}")
    
    def _get_or_create_tier(self, tier_name: str) -> QualityTier:
        """Get from cache or create new tier."""
        if tier_name not in self._tier_cache:
            self._tier_cache[tier_name] = self._create_tier(tier_name)
        return self._tier_cache[tier_name]
    
    def _create_tier(self, tier_name: str) -> QualityTier:
        """Create tier object. SLAP: get data, build object."""
        data = get_tier_data(tier_name)
        return self._build_tier_object(tier_name, data)
    
    def _build_tier_object(self, tier_name: str, data: Dict[str, Any]) -> QualityTier:
        """Build QualityTier object from data."""
        return QualityTier(
            level=TierLevel[tier_name],
            label=data['label'],
            emoji=data['emoji'],
            color=data['color'],
            description=data['description'],
            min_comments=data['min_comments'],
            max_comments=data['max_comments'],
        )
