"""Filter configuration - patterns for comment filtering."""

BOT_AUTHORS = [
    'bot', '[bot]', 'jenkins', 'sentry', 'emerge-tools',
    'duolingo', 'duolingo-jenkins', 'duolingo-wiz[bot]',
    'duolingo-wiz', 'duo-nitpicker-bot',
]

IGNORED_PATTERNS = [
    'seems legit', 'seemslegit', 'risk assessment changed',
    'no longer seems like you need my review', 'removing myself',
    "i'll unassign", 'perhaps you can reroll', 'seems valid',
    'we are past the patch deadline',
]

AI_AUTHORS = ['copilot-pull-request-reviewer', 'graphite-app']

AI_SUMMARY_MARKERS = ['## Pull Request Overview']

ACKNOWLEDGMENT_PATTERNS = [
    'lgtm', 'looks good', 'looks great', 'looks fine',
    'nice', 'great', 'awesome', 'perfect', 'thanks', 'thank you',
    'done', 'fixed', 'addressed', 'updated', 'approved',
    'agreed', 'agree', 'sounds good', '+1', 'same', 'same here',
    'cool', 'ship it',
]

ACTIONABLE_KEYWORDS = [
    'should', 'could', 'can you', 'please', 'consider', 'suggest',
    'recommend', 'try', 'use', 'change', 'rename', 'move', 'add',
    'remove', 'fix', 'update', 'instead', 'rather', 'better',
    'prefer', 'avoid', 'nit:', 'nit ', 'suggestion:', 'minor:', 'note:',
]

REVIEW_PLACEHOLDER_PATTERNS = [
    'some comments to follow', 'comments to follow',
    'deferring to', 'defer to', 'will leave', 'leaving to',
]
