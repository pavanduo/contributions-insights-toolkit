"""Domain model for PR Quality Tier."""

from dataclasses import dataclass
from enum import Enum


class TierLevel(Enum):
    """PR quality tier levels."""
    DIAMOND = "diamond"
    GOLD = "gold"
    SILVER = "silver"
    COPPER = "copper"
    AVERAGE = "average"
    BELOW_AVG = "below_avg"
    BAD = "bad"
    WORST = "worst"


@dataclass(frozen=True)
class QualityTier:
    """
    Immutable value object representing PR quality tier.
    
    Encapsulates tier logic and presentation details.
    """
    
    level: TierLevel
    label: str
    emoji: str
    color: str
    description: str
    min_comments: int
    max_comments: int
    
    def is_acceptable(self) -> bool:
        """Check if tier is considered acceptable quality."""
        acceptable_tiers = [
            TierLevel.DIAMOND,
            TierLevel.GOLD,
            TierLevel.SILVER,
            TierLevel.COPPER
        ]
        return self.level in acceptable_tiers
    
    def __post_init__(self):
        """Validate tier data."""
        if not self.label:
            raise ValueError("Tier label cannot be empty")
        if self.min_comments < 0:
            raise ValueError(f"Min comments cannot be negative: {self.min_comments}")
        if self.max_comments < self.min_comments:
            raise ValueError(
                f"Max comments ({self.max_comments}) must be >= min ({self.min_comments})"
            )

