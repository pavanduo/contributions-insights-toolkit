"""
Comment Filter

Filters PR comments based on various criteria (bots, patterns, AI reviewers).
Focused on filtering logic only (SRP).
"""

from typing import Dict, List
import re


class CommentFilter:
    """Filters comments based on configured rules."""
    
    def __init__(
        self,
        ignored_authors: List[str] = None,
        ignored_patterns: List[str] = None,
        filter_ai_reviewers: bool = False
    ):
        """Initialize filter with rules."""
        self._ignored_authors = ignored_authors or []
        self._ignored_patterns = ignored_patterns or []
        self._filter_ai_reviewers = filter_ai_reviewers
        
        # Compile patterns for efficiency
        self._compiled_patterns = [
            re.compile(pattern, re.IGNORECASE) 
            for pattern in self._ignored_patterns
        ]
    
    def is_ignored(self, comment: Dict) -> bool:
        """
        Check if comment should be ignored.
        
        Returns:
            True if comment should be filtered out
        """
        author = (comment.get('author') or comment.get('comment_author', '')).lower()
        body = (comment.get('body') or comment.get('comment_body', '')).lower()
        
        # Check ignored authors
        if any(ignored.lower() in author for ignored in self._ignored_authors):
            return True
        
        # Check AI reviewers if filtering enabled
        if self._filter_ai_reviewers:
            if any(ai in author for ai in ['graphite', 'copilot']):
                return True
        
        # Check ignored patterns in body
        for pattern in self._compiled_patterns:
            if pattern.search(body):
                return True
        
        # Check for empty reviews
        if not body or not body.strip():
            return True
        
        return False
    
    def filter_comments(self, comments: List[Dict]) -> Dict[str, List]:
        """
        Filter comments into valid and ignored.
        
        Returns:
            Dict with 'valid' and 'ignored' lists
        """
        valid = []
        ignored = []
        
        for comment in comments:
            if self.is_ignored(comment):
                ignored.append(comment)
            else:
                valid.append(comment)
        
        return {
            'valid': valid,
            'ignored': ignored
        }
