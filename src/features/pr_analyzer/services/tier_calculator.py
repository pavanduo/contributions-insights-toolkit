"""Tier Calculator - Uses domain business logic with caching."""
from typing import Dict, Any
from src.features.pr_analyzer.domain.tier_classifier import Tier, classify_pr


class TierCalculator:
    """Calculates PR quality tiers with caching. Uses domain layer."""

    def __init__(self):
        """Initialize with empty cache."""
        self._tier_cache: Dict[int, Tier] = {}

    def calculate_tier(self, count: int) -> Tier:
        """Calculate tier using domain. Validates and caches."""
        self._validate_count(count)
        return self._get_or_calculate(count)

    def _validate_count(self, count: int) -> None:
        """Validate count is non-negative."""
        if count < 0:
            raise ValueError(f"Count cannot be negative: {count}")

    def _get_or_calculate(self, count: int) -> Tier:
        """Get from cache or calculate using domain."""
        if count not in self._tier_cache:
            self._tier_cache[count] = classify_pr(count)
        return self._tier_cache[count]

    def get_tier_dict(self, count: int) -> Dict[str, Any]:
        """Get tier as dictionary for templates."""
        tier = self.calculate_tier(count)
        return self._tier_to_dict(tier)

    def _tier_to_dict(self, tier: Tier) -> Dict[str, Any]:
        """Convert Tier dataclass to dict."""
        return {'tier': tier.name, 'label': tier.label, 'color': tier.color,
                'emoji': tier.emoji, 'description': tier.description,
                'min_comments': tier.min_comments, 'max_comments': tier.max_comments}
