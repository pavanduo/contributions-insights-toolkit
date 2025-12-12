"""
Unit tests for BotFilter.

Achieves 100% coverage for bot filtering logic.
"""

import pytest
from src.filters.bot_filter import BotFilter
from src.domain.models.comment import Comment, CommentType


class TestBotFilter:
    """Test suite for BotFilter."""
    
    def setup_method(self):
        """Set up test fixture before each test."""
        self.filter = BotFilter()
    
    def test_filter_removes_duolingo_bot(self):
        """Test filter removes comments from duolingo bot."""
        comments = [
            Comment("1", "duolingo", "Auto comment", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 1
        assert filtered[0].author == "reviewer"
    
    def test_filter_removes_jenkins_bot(self):
        """Test filter removes comments from Jenkins bot."""
        comments = [
            Comment("1", "duolingo-jenkins", "Build passed", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 1
        assert filtered[0].author == "reviewer"
    
    def test_filter_removes_wiz_bot(self):
        """Test filter removes comments from Wiz security bot."""
        comments = [
            Comment("1", "duolingo-wiz[bot]", "Security scan", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 1
    
    def test_filter_is_case_insensitive(self):
        """Test filter is case-insensitive."""
        comments = [
            Comment("1", "DUOLINGO", "Auto comment", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "Duolingo-Jenkins", "Build passed", "2025-01-01", 123, CommentType.GENERAL),
            Comment("3", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 1
        assert filtered[0].author == "reviewer"
    
    def test_filter_keeps_human_comments(self):
        """Test filter keeps all human comments."""
        comments = [
            Comment("1", "alice", "Comment 1", "2025-01-01", 123, CommentType.REVIEW),
            Comment("2", "bob", "Comment 2", "2025-01-01", 123, CommentType.REVIEW),
            Comment("3", "charlie", "Comment 3", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 3
    
    def test_filter_with_empty_list(self):
        """Test filter handles empty list."""
        filtered = self.filter.filter([])
        assert filtered == []
    
    def test_filter_with_custom_bot_list(self):
        """Test filter with custom bot author list."""
        custom_filter = BotFilter(bot_authors=['mybot', 'testbot'])
        comments = [
            Comment("1", "mybot", "Bot comment", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "duolingo", "Should not be filtered", "2025-01-01", 123, CommentType.GENERAL),
            Comment("3", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = custom_filter.filter(comments)
        
        assert len(filtered) == 2
        assert filtered[0].author == "duolingo"
        assert filtered[1].author == "reviewer"
    
    def test_get_filter_name(self):
        """Test get_filter_name returns correct name."""
        assert self.filter.get_filter_name() == "BotFilter"
    
    def test_filter_removes_sentry_bot(self):
        """Test filter removes Sentry bot comments."""
        comments = [
            Comment("1", "sentry", "Error reported", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 1
    
    def test_filter_removes_emerge_tools_bot(self):
        """Test filter removes emerge-tools bot comments."""
        comments = [
            Comment("1", "emerge-tools", "Size analysis", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.filter.filter(comments)
        
        assert len(filtered) == 1

