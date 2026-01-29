"""Author Rules - Business rules for identifying author types."""
from typing import List

# Business Rule: Bot authors to ignore (not human reviewers, from 6d94d7f)
BOT_AUTHORS: List[str] = [
    'bot', '[bot]', 'jenkins', 'sentry', 'emerge-tools',
    'duolingo', 'duolingo-jenkins', 'duolingo-wiz[bot]',
    'duolingo-wiz', 'duo-nitpicker-bot',
]

# Business Rule: AI reviewer authors
AI_AUTHORS: List[str] = [
    'graphite', 'graphite-app', 'copilot', 'copilot-pull-request-reviewer',
]

# Business Rule: Patterns in comments to always ignore
IGNORED_PATTERNS: List[str] = [
    'seems legit', 'seemslegit', 'risk assessment changed',
    'no longer seems like you need my review', 'removing myself',
    "i'll unassign", 'perhaps you can reroll', 'seems valid',
    'we are past the patch deadline',
]


def is_bot_author(author: str) -> bool:
    """Check if author is a bot."""
    author_lower = author.lower()
    return any(bot in author_lower for bot in BOT_AUTHORS)


def is_ai_author(author: str) -> bool:
    """Check if author is an AI reviewer."""
    author_lower = author.lower()
    return any(ai in author_lower for ai in AI_AUTHORS)
