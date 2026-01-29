"""PR Quality Tier Configuration - Uses domain business logic."""
from typing import Any, Dict
from src.features.pr_analyzer.domain.tier_classifier import TIERS, classify_pr
from src.features.pr_analyzer.domain.acceptability import calculate_acceptability


def get_tier(valid_count: int) -> Dict[str, Any]:
    """Get tier info for comment count. Delegates to domain."""
    return _tier_to_dict(classify_pr(valid_count))


def _tier_to_dict(tier) -> Dict[str, Any]:
    """Convert Tier dataclass to dict."""
    return {'tier': tier.name, 'label': tier.label, 'color': tier.color,
            'emoji': tier.emoji, 'description': tier.description}


# Re-export for backwards compatibility
__all__ = ['TIERS', 'get_tier', 'calculate_acceptability']
