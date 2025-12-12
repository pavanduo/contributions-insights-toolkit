"""
Unit tests for generic CommentFilter (OCP design).

Tests data-driven filter behavior.
"""

import pytest
from src.filters.comment_filter import CommentFilter
from src.domain.models.comment import Comment, CommentType


class TestCommentFilter:
    """Test suite for generic CommentFilter."""
    
    def test_filter_with_author_extractor(self):
        """Test filtering on author field."""
        filter_instance = CommentFilter(
            name="TestAuthorFilter",
            patterns=['bot', 'jenkins'],
            extractor=lambda c: c.author
        )
        
        comments = [
            Comment("1", "bot-user", "text", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "human", "text", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = filter_instance.filter(comments)
        
        assert len(filtered) == 1
        assert filtered[0].author == "human"
    
    def test_filter_with_body_extractor(self):
        """Test filtering on body field."""
        filter_instance = CommentFilter(
            name="TestBodyFilter",
            patterns=['seems legit', 'LGTM'],
            extractor=lambda c: c.body
        )
        
        comments = [
            Comment("1", "user", "seems legit", "2025-01-01", 123, CommentType.REVIEW),
            Comment("2", "user", "real feedback", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = filter_instance.filter(comments)
        
        assert len(filtered) == 1
        assert filtered[0].body == "real feedback"
    
    def test_filter_is_case_insensitive(self):
        """Test filter is case-insensitive."""
        filter_instance = CommentFilter(
            name="CaseTest",
            patterns=['BOT'],
            extractor=lambda c: c.author
        )
        
        comments = [
            Comment("1", "Bot-User", "text", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "human", "text", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = filter_instance.filter(comments)
        assert len(filtered) == 1
    
    def test_get_filter_name(self):
        """Test get_filter_name returns configured name."""
        filter_instance = CommentFilter(
            name="MyCustomFilter",
            patterns=[],
            extractor=lambda c: c.author
        )
        
        assert filter_instance.get_filter_name() == "MyCustomFilter"
    
    def test_filter_with_empty_patterns(self):
        """Test filter with no patterns keeps all comments."""
        filter_instance = CommentFilter(
            name="EmptyFilter",
            patterns=[],
            extractor=lambda c: c.author
        )
        
        comments = [
            Comment("1", "user1", "text", "2025-01-01", 123, CommentType.REVIEW),
            Comment("2", "user2", "text", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = filter_instance.filter(comments)
        assert len(filtered) == 2
    
    def test_filter_with_multiple_patterns(self):
        """Test filter matches any pattern."""
        filter_instance = CommentFilter(
            name="MultiPattern",
            patterns=['bot', 'jenkins', 'wiz'],
            extractor=lambda c: c.author
        )
        
        comments = [
            Comment("1", "jenkins-bot", "text", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "wiz-scanner", "text", "2025-01-01", 123, CommentType.GENERAL),
            Comment("3", "human", "text", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = filter_instance.filter(comments)
        assert len(filtered) == 1
    
    def test_extendable_via_custom_extractor(self):
        """Test OCP: Extend via custom extractor without code changes."""
        # Custom extractor: combine author + body
        def custom_extractor(c: Comment) -> str:
            return f"{c.author} {c.body}"
        
        filter_instance = CommentFilter(
            name="CustomExtractor",
            patterns=['bot says hello'],
            extractor=custom_extractor
        )
        
        comments = [
            Comment("1", "bot", "says hello", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "human", "says hi", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = filter_instance.filter(comments)
        assert len(filtered) == 1
        assert filtered[0].author == "human"

