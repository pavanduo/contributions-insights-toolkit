"""
Tier Calculator Service - < 100 lines, methods < 15 lines.

Uses data-driven approach instead of if-elif chains.
"""

from src.domain.models.quality_tier import QualityTier, TierLevel
from src.config.tier_config import (
    get_tier_for_count,
    get_tier_data,
    is_acceptable_tier
)


class TierCalculator:
    """
    Calculates PR quality tier.
    
    Data-driven design following Clean Code principles.
    """
    
    def calculate_tier(self, count: int) -> QualityTier:
        """
        Calculate quality tier for comment count.
        
        Small method < 15 lines using data-driven approach.
        """
        self._validate_count(count)
        tier_name = get_tier_for_count(count)
        tier_data = get_tier_data(tier_name)
        return self._build_tier(tier_name, tier_data)
    
    def _validate_count(self, count: int) -> None:
        """Validate comment count."""
        if count < 0:
            raise ValueError(
                f"Comment count cannot be negative: {count}"
            )
    
    def _build_tier(
        self,
        tier_name: str,
        data: dict
    ) -> QualityTier:
        """Build QualityTier from data."""
        return QualityTier(
            level=TierLevel[tier_name],
            label=data['label'],
            emoji=data['emoji'],
            color=data['color'],
            description=data['description'],
            min_comments=data['min_comments'],
            max_comments=data['max_comments'],
        )
