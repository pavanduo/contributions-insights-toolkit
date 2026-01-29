"""Factory for creating comment filters with default config."""

from typing import Dict
from src.features.code_review.analyzers.comment_filter import CommentFilter


def create_default_filter() -> CommentFilter:
    """Create filter with default configuration."""
    return CommentFilter(_build_config())


def _build_config() -> Dict:
    """Build config dict from filter_config module."""
    from src.infrastructure.config.filter_config import (
        BOT_AUTHORS, IGNORED_PATTERNS, ACKNOWLEDGMENT_PATTERNS,
        ACTIONABLE_KEYWORDS, AI_SUMMARY_MARKERS
    )
    from src.infrastructure.config.filter_thresholds import (
        VERY_SHORT_THRESHOLD, SHORT_THRESHOLD, ACKNOWLEDGMENT_MAX_LENGTH
    )
    return _assemble_config(BOT_AUTHORS, IGNORED_PATTERNS, ACKNOWLEDGMENT_PATTERNS,
                            ACTIONABLE_KEYWORDS, AI_SUMMARY_MARKERS,
                            VERY_SHORT_THRESHOLD, SHORT_THRESHOLD, ACKNOWLEDGMENT_MAX_LENGTH)


def _assemble_config(authors, patterns, ack, action, ai, vs, s, am) -> Dict:
    """Assemble config dictionary."""
    return {
        'ignored_authors': authors, 'ignored_patterns': patterns,
        'ack_patterns': ack, 'actionable_keywords': action,
        'ai_summary_markers': ai, 'very_short_threshold': vs,
        'short_threshold': s, 'ack_max_length': am, 'quality_threshold': 65
    }
