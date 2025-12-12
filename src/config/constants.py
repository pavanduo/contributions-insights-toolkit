"""
General configuration constants - < 100 lines.

Tier and filter configs moved to separate files.
"""


class Limits:
    """Various limits and boundaries."""
    
    MAX_FUNCTION_LINES = 15
    MAX_FILE_LINES = 100
    MAX_FUNCTION_ARGS = 3
    DEFAULT_PR_FETCH_LIMIT = 100
    COMMENT_BATCH_SIZE = 50


class FilePatterns:
    """File naming patterns."""
    
    PR_BREAKDOWN_PREFIX = 'pr_breakdown_'
    CODE_REVIEW_PREFIX = 'code_review_analysis_'
    JIRA_DASHBOARD_PREFIX = 'jira_'
    COMPARISON_FILE = 'comparison.html'
    ENGINEER_COMPARISON_FILE = 'engineer_comparison.html'


class DateFormats:
    """Standard date format strings."""
    
    ISO_FORMAT = '%Y-%m-%d'
    DATETIME_FORMAT = '%Y-%m-%d %H:%M:%S'
    DISPLAY_FORMAT = '%B %d, %Y'


class ErrorMessages:
    """Standard error messages."""
    
    INVALID_PR_NUMBER = "PR number must be positive"
    INVALID_USERNAME = "Username cannot be empty"
    INVALID_DATE = "Date must be in YYYY-MM-DD format"
    FETCH_FAILED = "Failed to fetch from {source}: {error}"
    FILE_NOT_FOUND = "Required file not found: {path}"
    INVALID_CONFIG = "Invalid configuration: {details}"


class Colors:
    """General color codes."""
    
    INFO = '#e8f4f8'
    SUCCESS = '#d4edda'
    WARNING = '#fff3cd'
    ERROR = '#f8d7da'
    NEUTRAL = '#f0f0f0'


class Symbols:
    """Common symbols and emojis."""
    
    CHECK = '✅'
    CROSS = '❌'
    WARNING = '⚠️'
    INFO = 'ℹ️'
    STAR = '⭐'
