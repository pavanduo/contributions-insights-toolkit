"""Author Rules - Business rules for identifying author types."""
from typing import List

# Business Rule: Bot authors to ignore (not human reviewers)
BOT_AUTHORS: List[str] = [
    'bot', '[bot]', 'jenkins', 'sentry', 'emerge-tools',
    'duolingo', 'duolingo-jenkins', 'duolingo-wiz[bot]', 'duolingo-wiz',
]

# Business Rule: AI reviewer authors
AI_AUTHORS: List[str] = [
    'graphite', 'graphite-app', 'copilot', 'copilot-pull-request-reviewer',
]

# Business Rule: Patterns in comments to always ignore
IGNORED_PATTERNS: List[str] = [
    r'^reroll$',
    r'^/reroll$',
]


def is_bot_author(author: str) -> bool:
    """Check if author is a bot."""
    author_lower = author.lower()
    return any(bot in author_lower for bot in BOT_AUTHORS)


def is_ai_author(author: str) -> bool:
    """Check if author is an AI reviewer."""
    author_lower = author.lower()
    return any(ai in author_lower for ai in AI_AUTHORS)
