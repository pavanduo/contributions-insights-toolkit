"""Score Adjustments - Scoring rules for comment quality."""
from dataclasses import dataclass


@dataclass(frozen=True)
class ScoreAdjustments:
    """Score adjustments for quality indicators."""
    base_score: int = 50
    # Deductions
    very_short_deduct: int = 35
    short_deduct: int = 15
    ai_summary_deduct: int = 40
    ack_only_deduct: int = 30
    review_no_action_deduct: int = 20
    general_deduct: int = 10
    # Boosts
    actionable_boost: int = 30
    question_boost: int = 15
    code_ref_boost: int = 10
    substantive_boost: int = 10


DEFAULT_ADJUSTMENTS = ScoreAdjustments()
