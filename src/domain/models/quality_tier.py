"""Domain model for PR Quality Tier."""
from typing import Any, Dict, List, Optional, Tuple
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
    """Immutable value object representing PR quality tier."""
    
    level: TierLevel
    label: str
    emoji: str
    color: str
    description: str
    min_comments: int
    max_comments: int
    
    def is_acceptable(self) -> bool:
        """Check if tier is acceptable. SLAP: define list, check."""
        acceptable = [TierLevel.DIAMOND, TierLevel.GOLD, TierLevel.SILVER, TierLevel.COPPER]
        return self.level in acceptable
    
    def __post_init__(self) -> None:
        """Validate tier data. SLAP: validate fields."""
        self._validate_fields()
        if self.description is None:
            object.__setattr__(self, 'description', '')

    def _validate_fields(self) -> None:
        """Validate all tier fields."""
        self._validate_label()
        self._validate_comments()

    def _validate_label(self) -> None:
        """Validate label is not empty."""
        if not self.label:
            raise ValueError("Tier label cannot be empty")

    def _validate_comments(self) -> None:
        """Validate comment thresholds."""
        if self.min_comments < 0:
            raise ValueError(f"Min comments cannot be negative: {self.min_comments}")
        if self.max_comments < self.min_comments:
            raise ValueError(f"Max comments ({self.max_comments}) must be >= min ({self.min_comments})")
