"""Quality Rules - Business rules for comment quality patterns."""
from typing import List

# Business Rule: Keywords indicating actionable feedback
ACTIONABLE_KEYWORDS: List[str] = [
    'should', 'could', 'would', 'consider', 'suggest',
    'please', 'need', 'must', 'fix', 'change', 'update',
    'add', 'remove', 'refactor', 'rename', 'move', 'extract',
]

# Business Rule: Acknowledgment patterns (low-value feedback)
ACKNOWLEDGMENT_PATTERNS: List[str] = [
    'lgtm', 'looks good', 'approved', 'sounds good', 'seems good',
    'thanks', 'thank you', 'done', 'fixed', 'addressed',
    'nice', 'great', 'awesome', 'perfect', 'cool', 'ok', 'okay',
]

# Business Rule: AI summary markers (auto-generated, not human review)
AI_SUMMARY_MARKERS: List[str] = [
    '## Pull Request Overview',
    '## PR Overview',
    '## Summary of Pull Request',
    'Copilot reviewed',
]
