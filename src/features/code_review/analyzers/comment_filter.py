"""
Comment Filter - Refactored for <15 lines per method
"""

from typing import Dict, List, Optional
import re


class CommentFilter:
    """Filters comments. All methods ≤5 lines (SLAP)."""
    
    def __init__(
        self,
        ignored_authors: List[str] = None,
        ignored_patterns: List[str] = None,
        filter_ai_reviewers: bool = False
    ):
        """Initialize filter. SLAP: set fields, compile patterns."""
        self._set_filter_config(ignored_authors, ignored_patterns, filter_ai_reviewers)
        self._compiled_patterns = [re.compile(p, re.IGNORECASE) for p in self._ignored_patterns]
    
    def is_ignored(self, comment: Dict) -> bool:
        """Check if ignored. SLAP: extract fields, check criteria."""
        author, body = self._extract_comment_parts(comment)
        return self._should_ignore(author, body)
    
    def filter_comments(self, comments: List[Dict]) -> Dict[str, List]:
        """Filter comments into valid and ignored. SLAP: partition."""
        valid, ignored = self._partition_comments(comments)
        return {'valid': valid, 'ignored': ignored}
    
    # Private helpers
    
    def _set_filter_config(
        self,
        ignored_authors: Optional[List[str]],
        ignored_patterns: Optional[List[str]],
        filter_ai: bool
    ) -> None:
        """Set filter configuration."""
        self._ignored_authors = ignored_authors or []
        self._ignored_patterns = ignored_patterns or []
        self._filter_ai_reviewers = filter_ai
    
    def _extract_comment_parts(self, comment: Dict) -> tuple:
        """Extract author and body."""
        author = self._get_author(comment).lower()
        body = self._get_body(comment).lower()
        return author, body
    
    def _should_ignore(self, author: str, body: str) -> bool:
        """Check if should be ignored."""
        return (self._is_ignored_author(author) or 
                self._is_ai_reviewer(author) or 
                self._matches_pattern(body) or 
                self._is_empty(body))
    
    def _partition_comments(self, comments: List[Dict]) -> tuple:
        """Partition into valid and ignored."""
        valid, ignored = [], []
        for c in comments:
            (ignored if self.is_ignored(c) else valid).append(c)
        return valid, ignored
    
    def _get_author(self, comment: Dict) -> str:
        """Extract author."""
        return comment.get('author') or comment.get('comment_author', '')
    
    def _get_body(self, comment: Dict) -> str:
        """Extract body."""
        return comment.get('body') or comment.get('comment_body', '')
    
    def _is_ignored_author(self, author: str) -> bool:
        """Check if author ignored."""
        return any(ignored.lower() in author for ignored in self._ignored_authors)
    
    def _is_ai_reviewer(self, author: str) -> bool:
        """Check if AI reviewer."""
        return self._filter_ai_reviewers and any(ai in author for ai in ['graphite', 'copilot'])
    
    def _matches_pattern(self, body: str) -> bool:
        """Check if matches pattern."""
        return any(pattern.search(body) for pattern in self._compiled_patterns)
    
    def _is_empty(self, body: str) -> bool:
        """Check if empty."""
        return not body or not body.strip()
