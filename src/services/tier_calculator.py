"""
Tier Calculator Service.

Single Responsibility: Calculate PR quality tier based on comment count.
"""

from src.domain.models.quality_tier import QualityTier, TierLevel
from src.config.constants import TierThresholds, TierColors, TierEmojis


class TierCalculator:
    """
    Calculates PR quality tier based on valid comment count.
    
    Follows Single Responsibility Principle - only calculates tiers.
    Follows Open/Closed Principle - easy to extend with new tiers.
    """
    
    def calculate_tier(self, valid_comment_count: int) -> QualityTier:
        """
        Calculate quality tier for a PR.
        
        Args:
            valid_comment_count: Number of valid comments (filtered)
            
        Returns:
            QualityTier object with tier details
            
        Raises:
            ValueError: If comment count is negative
        """
        if valid_comment_count < 0:
            raise ValueError(
                f"Comment count cannot be negative: {valid_comment_count}"
            )
        
        # Diamond tier
        if valid_comment_count <= TierThresholds.DIAMOND_MAX:
            return self._create_tier(
                TierLevel.DIAMOND,
                'Diamond',
                TierEmojis.DIAMOND,
                TierColors.DIAMOND,
                'Perfect',
                TierThresholds.DIAMOND_MIN,
                TierThresholds.DIAMOND_MAX
            )
        
        # Gold tier
        if valid_comment_count <= TierThresholds.GOLD_MAX:
            return self._create_tier(
                TierLevel.GOLD,
                'Gold',
                TierEmojis.GOLD,
                TierColors.GOLD,
                'Excellent',
                TierThresholds.GOLD_MIN,
                TierThresholds.GOLD_MAX
            )
        
        # Silver tier
        if valid_comment_count <= TierThresholds.SILVER_MAX:
            return self._create_tier(
                TierLevel.SILVER,
                'Silver',
                TierEmojis.SILVER,
                TierColors.SILVER,
                'Good',
                TierThresholds.SILVER_MIN,
                TierThresholds.SILVER_MAX
            )
        
        # Copper tier
        if valid_comment_count <= TierThresholds.COPPER_MAX:
            return self._create_tier(
                TierLevel.COPPER,
                'Copper',
                TierEmojis.COPPER,
                TierColors.COPPER,
                'Acceptable',
                TierThresholds.COPPER_MIN,
                TierThresholds.COPPER_MAX
            )
        
        # Average tier
        if valid_comment_count <= TierThresholds.AVERAGE_MAX:
            return self._create_tier(
                TierLevel.AVERAGE,
                'Average',
                TierEmojis.AVERAGE,
                TierColors.AVERAGE,
                'Average',
                TierThresholds.AVERAGE_MIN,
                TierThresholds.AVERAGE_MAX
            )
        
        # Below Average tier
        if valid_comment_count <= TierThresholds.BELOW_AVG_MAX:
            return self._create_tier(
                TierLevel.BELOW_AVG,
                'Below Avg',
                TierEmojis.BELOW_AVG,
                TierColors.BELOW_AVG,
                'Below Average',
                TierThresholds.BELOW_AVG_MIN,
                TierThresholds.BELOW_AVG_MAX
            )
        
        # Bad tier
        if valid_comment_count <= TierThresholds.BAD_MAX:
            return self._create_tier(
                TierLevel.BAD,
                'Bad',
                TierEmojis.BAD,
                TierColors.BAD,
                'Very High',
                TierThresholds.BAD_MIN,
                TierThresholds.BAD_MAX
            )
        
        # Worst tier
        return self._create_tier(
            TierLevel.WORST,
            'Worst',
            TierEmojis.WORST,
            TierColors.WORST,
            'Extreme',
            TierThresholds.WORST_MIN,
            TierThresholds.WORST_MAX
        )
    
    def _create_tier(
        self,
        level: TierLevel,
        label: str,
        emoji: str,
        color: str,
        description: str,
        min_comments: int,
        max_comments: int
    ) -> QualityTier:
        """
        Factory method to create QualityTier.
        
        Small, focused helper method (Clean Code principle).
        """
        return QualityTier(
            level=level,
            label=label,
            emoji=emoji,
            color=color,
            description=description,
            min_comments=min_comments,
            max_comments=max_comments
        )

