"""Quality Rules - Business rules for comment quality patterns."""
from typing import List

# Business Rule: Keywords indicating actionable feedback (from 6d94d7f)
ACTIONABLE_KEYWORDS: List[str] = [
    'should', 'could', 'can you', 'please', 'consider', 'suggest',
    'recommend', 'try', 'use', 'change', 'rename', 'move', 'add',
    'remove', 'fix', 'update', 'instead', 'rather', 'better',
    'prefer', 'avoid', 'nit:', 'nit ', 'suggestion:', 'minor:', 'note:',
]

# Business Rule: Acknowledgment patterns (low-value feedback, from 6d94d7f)
ACKNOWLEDGMENT_PATTERNS: List[str] = [
    'lgtm', 'looks good', 'looks great', 'looks fine',
    'nice', 'great', 'awesome', 'perfect', 'thanks', 'thank you',
    'done', 'fixed', 'addressed', 'updated', 'approved',
    'agreed', 'agree', 'sounds good', '+1', 'same', 'same here',
    'cool', 'ship it',
]

# Business Rule: AI summary markers (auto-generated, from 6d94d7f)
AI_SUMMARY_MARKERS: List[str] = ['## Pull Request Overview']
