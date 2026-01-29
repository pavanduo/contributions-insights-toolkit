"""Factory for creating comment filters with domain rules."""
from typing import Dict
from src.features.pr_analyzer.analyzers.comment_filter import CommentFilter
from src.features.pr_analyzer.domain.quality_rules import (
    ACTIONABLE_KEYWORDS, ACKNOWLEDGMENT_PATTERNS, AI_SUMMARY_MARKERS
)
from src.features.pr_analyzer.domain.quality_thresholds import DEFAULT_THRESHOLDS
from src.features.pr_analyzer.domain.author_rules import BOT_AUTHORS, IGNORED_PATTERNS


def create_default_filter() -> CommentFilter:
    """Create filter with default configuration."""
    return CommentFilter(_build_config())


def _build_config() -> Dict:
    """Build config from domain rules."""
    return {**_get_patterns(), **_get_thresholds()}


def _get_patterns() -> Dict:
    """Get pattern configurations from domain."""
    return {
        'ignored_authors': BOT_AUTHORS, 'ignored_patterns': IGNORED_PATTERNS,
        'ack_patterns': ACKNOWLEDGMENT_PATTERNS, 'actionable_keywords': ACTIONABLE_KEYWORDS,
        'ai_summary_markers': AI_SUMMARY_MARKERS,
    }


def _get_thresholds() -> Dict:
    """Get threshold configurations from domain."""
    t = DEFAULT_THRESHOLDS
    return {
        'very_short_threshold': t.very_short, 'short_threshold': t.short,
        'ack_max_length': t.ack_max_length, 'quality_threshold': t.min_score,
    }
