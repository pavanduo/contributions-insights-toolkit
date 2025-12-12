"""Filter configuration - < 100 lines."""

from typing import List


# Bot authors to ignore
BOT_AUTHORS: List[str] = [
    'duolingo',
    'duolingo-jenkins',
    'duolingo-wiz[bot]',
    'duolingo-wiz',
    'sentry',
    'emerge-tools',
]

# AI reviewers (keep valuable feedback)
AI_AUTHORS: List[str] = [
    'graphite',
    'copilot',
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
    'seems valid',
]

# Copilot summary patterns (filter these AI comments)
COPILOT_SUMMARY_PATTERNS: List[str] = [
    'pr overview',
    'summary of changes',
    'this pr',
]

