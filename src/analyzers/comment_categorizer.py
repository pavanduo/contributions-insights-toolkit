"""
Comment Categorizer - Refactored for <15 lines per method
"""

from typing import Dict, List
from collections import defaultdict


class CommentCategorizer:
    """Categorizes comments. All methods ≤5 lines (SLAP)."""
    
    def __init__(self, category_definitions: Dict):
        """Initialize with category definitions."""
        self.category_definitions = category_definitions
    
    def categorize(self, comment_body: str) -> str:
        """Categorize single comment. SLAP: search then return."""
        body_lower = comment_body.lower()
        category = self._find_matching_category(body_lower)
        return category or 'Other'
    
    def categorize_all(self, comments: List[Dict]) -> Dict[str, List]:
        """Categorize all comments. SLAP: init, categorize, return."""
        categorized = defaultdict(list)
        self._categorize_comments(comments, categorized)
        return dict(categorized)
    
    def _categorize_comments(self, comments: List[Dict], categorized: defaultdict) -> None:
        """Categorize each comment."""
        for comment in comments:
            body = comment.get('body') or comment.get('comment_body', '')
            if body:
                category = self.categorize(body)
                categorized[category].append(comment)
    
    def get_sorted_categories(self, categorized: Dict[str, List]) -> List[tuple]:
        """Sort categories by comment count."""
        return sorted(categorized.items(), key=lambda item: len(item[1]), reverse=True)
    
    # Private helper
    
    def _find_matching_category(self, body_lower: str) -> str:
        """Find first matching category."""
        for category, keywords in self.category_definitions.items():
            if any(keyword.lower() in body_lower for keyword in keywords):
                return category
        return None
