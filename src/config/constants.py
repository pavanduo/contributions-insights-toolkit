"""
Configuration constants for the toolkit.

Centralizes all magic numbers and strings to follow Clean Code principles.
"""

from typing import List


class TierThresholds:
    """PR quality tier thresholds."""
    
    DIAMOND_MIN = 0
    DIAMOND_MAX = 0
    
    GOLD_MIN = 1
    GOLD_MAX = 2
    
    SILVER_MIN = 3
    SILVER_MAX = 4
    
    COPPER_MIN = 5
    COPPER_MAX = 7
    
    AVERAGE_MIN = 8
    AVERAGE_MAX = 10
    
    BELOW_AVG_MIN = 11
    BELOW_AVG_MAX = 14
    
    BAD_MIN = 15
    BAD_MAX = 20
    
    WORST_MIN = 21
    WORST_MAX = 999_999  # Effectively unlimited


class FilterPatterns:
    """Patterns for comment filtering."""
    
    # Bot authors to ignore
    BOT_AUTHORS: List[str] = [
        'duolingo',
        'duolingo-jenkins',
        'duolingo-wiz[bot]',
        'duolingo-wiz',
        'sentry',
        'emerge-tools'
    ]
    
    # AI reviewers (keep valuable feedback)
    AI_AUTHORS: List[str] = [
        'graphite',
        'copilot'
    ]
    
    # Automated comment patterns to ignore
    IGNORED_PATTERNS: List[str] = [
        'seems legit',
        'Risk assessment changed',
        'removing myself',
        "i'll unassign",
        'No longer seems like you need my review',
        'past the patch deadline',
        'perhaps you can reroll?',
        'seems valid'
    ]
    
    # Copilot summary patterns (filter these specific AI comments)
    COPILOT_SUMMARY_PATTERNS: List[str] = [
        'pr overview',
        'summary of changes',
        'this pr'
    ]


class TierColors:
    """Color codes for tier visualization."""
    
    DIAMOND = '#e8f4f8'
    GOLD = '#fff8dc'
    SILVER = '#f0f0f0'
    COPPER = '#ffe4c4'
    AVERAGE = '#ffebcd'
    BELOW_AVG = '#ffd7a3'
    BAD = '#ff9999'
    WORST = '#ff6666'


class TierEmojis:
    """Emoji representations for tiers."""
    
    DIAMOND = '💎'
    GOLD = '🥇'
    SILVER = '🥈'
    COPPER = '🥉'
    AVERAGE = '📊'
    BELOW_AVG = '⚠️'
    BAD = '⛔'
    WORST = '🚨'


class Limits:
    """Various limits and boundaries."""
    
    MAX_FUNCTION_LINES = 30
    MAX_FILE_LINES = 300
    MAX_FUNCTION_ARGS = 3
    DEFAULT_PR_FETCH_LIMIT = 100
    COMMENT_BATCH_SIZE = 50


class FilePatterns:
    """File naming patterns."""
    
    PR_BREAKDOWN_PREFIX = 'pr_breakdown_'
    CODE_REVIEW_PREFIX = 'code_review_analysis_'
    JIRA_DASHBOARD_PREFIX = 'jira_'
    COMPARISON_FILE = 'comparison.html'
    STAFF_COMPARISON_FILE = 'staff_comparison.html'


class DateFormats:
    """Standard date format strings."""
    
    ISO_FORMAT = '%Y-%m-%d'
    DATETIME_FORMAT = '%Y-%m-%d %H:%M:%S'
    DISPLAY_FORMAT = '%B %d, %Y'


class ErrorMessages:
    """Standard error messages."""
    
    INVALID_PR_NUMBER = "PR number must be a positive integer"
    INVALID_USERNAME = "Username cannot be empty"
    INVALID_DATE = "Date must be in YYYY-MM-DD format"
    FETCH_FAILED = "Failed to fetch data from {source}: {error}"
    FILE_NOT_FOUND = "Required file not found: {path}"
    INVALID_CONFIG = "Invalid configuration: {details}"

