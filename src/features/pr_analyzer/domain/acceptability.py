"""Acceptability Rules - Core business logic for PR review acceptability."""
from typing import Dict, Tuple
from src.features.pr_analyzer.domain.tier_classifier import TIERS


def calculate_acceptability(tier_distribution: Dict[str, int]) -> Tuple[int, int]:
    """Calculate acceptable vs unacceptable PR counts.
    
    Business Rule: A PR is acceptable if it falls in an acceptable tier.
    """
    acceptable = _count_acceptable(tier_distribution)
    unacceptable = _count_unacceptable(tier_distribution)
    return acceptable, unacceptable


def _count_acceptable(dist: Dict[str, int]) -> int:
    """Count PRs in acceptable tiers."""
    return sum(dist.get(t.name, 0) for t in TIERS if t.is_acceptable)


def _count_unacceptable(dist: Dict[str, int]) -> int:
    """Count PRs in unacceptable tiers."""
    return sum(dist.get(t.name, 0) for t in TIERS if not t.is_acceptable)


def is_acceptable_tier(tier_name: str) -> bool:
    """Check if a tier name is acceptable."""
    for tier in TIERS:
        if tier.name == tier_name:
            return tier.is_acceptable
    return False
