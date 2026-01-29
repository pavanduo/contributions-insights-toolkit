"""PR Analyzer Domain - Core business logic."""
from src.features.pr_analyzer.domain.tier_classifier import Tier, TIERS, classify_pr
from src.features.pr_analyzer.domain.quality_thresholds import (
    QualityThresholds, DEFAULT_THRESHOLDS
)
from src.features.pr_analyzer.domain.score_adjustments import (
    ScoreAdjustments, DEFAULT_ADJUSTMENTS
)
from src.features.pr_analyzer.domain.quality_rules import (
    ACTIONABLE_KEYWORDS, ACKNOWLEDGMENT_PATTERNS, AI_SUMMARY_MARKERS
)
from src.features.pr_analyzer.domain.author_rules import (
    BOT_AUTHORS, AI_AUTHORS, IGNORED_PATTERNS,
    is_bot_author, is_ai_author
)
from src.features.pr_analyzer.domain.acceptability import (
    calculate_acceptability, is_acceptable_tier
)

__all__ = [
    'Tier', 'TIERS', 'classify_pr',
    'QualityThresholds', 'DEFAULT_THRESHOLDS',
    'ScoreAdjustments', 'DEFAULT_ADJUSTMENTS',
    'ACTIONABLE_KEYWORDS', 'ACKNOWLEDGMENT_PATTERNS', 'AI_SUMMARY_MARKERS',
    'BOT_AUTHORS', 'AI_AUTHORS', 'IGNORED_PATTERNS',
    'is_bot_author', 'is_ai_author',
    'calculate_acceptability', 'is_acceptable_tier',
]
