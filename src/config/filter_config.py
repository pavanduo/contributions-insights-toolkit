"""Filter configuration for comment filtering."""

# Bot account patterns to filter
# These are common bot account names. Add your company-specific bots here.
BOT_AUTHORS = [
    'bot',
    '[bot]',
    'jenkins',
    'sentry',
    'emerge-tools',
    # Example company-specific bots (included as examples, remove if not applicable):
    'duolingo',
    'duolingo-jenkins',
    'duolingo-wiz[bot]',
    'duolingo-wiz',
    # Add your company-specific bots below:
    # 'your-company-bot',
]

# Comment patterns to ignore (automated/non-actionable comments)
IGNORED_PATTERNS = [
    'seems legit',
    'seemslegit',
    'risk assessment changed',
    'no longer seems like you need my review',
    'removing myself',
    "i'll unassign",
    'perhaps you can reroll',
    'seems valid',
    'we are past the patch deadline',
]

# AI reviewer patterns
AI_PATTERNS = [
    'copilot',
    'graphite',
]

# AI reviewer account names (for AI-specific filtering)
AI_AUTHORS = [
    'copilot',
    'graphite-app',
]
