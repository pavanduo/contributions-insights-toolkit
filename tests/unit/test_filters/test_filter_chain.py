"""
Unit tests for FilterChain.

Tests Chain of Responsibility pattern implementation.
"""

import pytest
from src.filters.filter_chain import FilterChain
from src.filters.bot_filter import BotFilter
from src.filters.pattern_filter import PatternFilter
from src.domain.models.comment import Comment, CommentType


class TestFilterChain:
    """Test suite for FilterChain."""
    
    def setup_method(self):
        """Set up test fixture before each test."""
        self.chain = FilterChain()
    
    def test_empty_chain_returns_all_comments(self):
        """Test empty chain returns all comments unchanged."""
        comments = [
            Comment("1", "reviewer", "Comment 1", "2025-01-01", 123, CommentType.REVIEW),
            Comment("2", "reviewer", "Comment 2", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.chain.apply(comments)
        
        assert len(filtered) == 2
    
    def test_add_single_filter(self):
        """Test adding and using a single filter."""
        self.chain.add_filter(BotFilter())
        
        comments = [
            Comment("1", "duolingo", "Bot comment", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real comment", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.chain.apply(comments)
        
        assert len(filtered) == 1
        assert filtered[0].author == "reviewer"
    
    def test_add_multiple_filters(self):
        """Test adding and using multiple filters in sequence."""
        self.chain.add_filter(BotFilter()).add_filter(PatternFilter())
        
        comments = [
            Comment("1", "duolingo", "Bot comment", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "seems legit", "2025-01-01", 123, CommentType.REVIEW),
            Comment("3", "reviewer", "Real feedback", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.chain.apply(comments)
        
        assert len(filtered) == 1
        assert filtered[0].body == "Real feedback"
    
    def test_filters_applied_in_order(self):
        """Test filters are applied in the order they were added."""
        bot_filter = BotFilter()
        pattern_filter = PatternFilter()
        
        self.chain.add_filter(bot_filter).add_filter(pattern_filter)
        
        # First, bots are removed, then patterns
        comments = [
            Comment("1", "duolingo", "seems legit", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "seems legit", "2025-01-01", 123, CommentType.REVIEW),
            Comment("3", "reviewer", "Good feedback", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        filtered = self.chain.apply(comments)
        
        # duolingo filtered by BotFilter, "seems legit" filtered by PatternFilter
        assert len(filtered) == 1
        assert filtered[0].body == "Good feedback"
    
    def test_fluent_interface_chaining(self):
        """Test fluent interface allows method chaining."""
        result = (self.chain
                 .add_filter(BotFilter())
                 .add_filter(PatternFilter()))
        
        assert result is self.chain
        assert len(self.chain.get_filter_names()) == 2
    
    def test_get_filter_names(self):
        """Test get_filter_names returns correct filter names."""
        self.chain.add_filter(BotFilter()).add_filter(PatternFilter())
        
        names = self.chain.get_filter_names()
        
        assert len(names) == 2
        assert names[0] == "BotFilter"
        assert names[1] == "PatternFilter"
    
    def test_get_filter_names_empty_chain(self):
        """Test get_filter_names on empty chain."""
        names = self.chain.get_filter_names()
        assert names == []
    
    def test_clear_removes_all_filters(self):
        """Test clear removes all filters from chain."""
        self.chain.add_filter(BotFilter()).add_filter(PatternFilter())
        assert len(self.chain.get_filter_names()) == 2
        
        self.chain.clear()
        
        assert len(self.chain.get_filter_names()) == 0
        
        # After clear, chain should not filter anything
        comments = [
            Comment("1", "duolingo", "Bot comment", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "seems legit", "2025-01-01", 123, CommentType.REVIEW)
        ]
        filtered = self.chain.apply(comments)
        assert len(filtered) == 2
    
    def test_apply_with_empty_comment_list(self):
        """Test apply handles empty comment list."""
        self.chain.add_filter(BotFilter())
        filtered = self.chain.apply([])
        assert filtered == []
    
    def test_complex_filtering_scenario(self):
        """Test complex real-world filtering scenario."""
        self.chain.add_filter(BotFilter()).add_filter(PatternFilter())
        
        comments = [
            Comment("1", "duolingo", "Auto deploy", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "duolingo-jenkins", "Build passed", "2025-01-01", 123, CommentType.GENERAL),
            Comment("3", "reviewer1", "seems legit", "2025-01-01", 123, CommentType.REVIEW),
            Comment("4", "reviewer1", "Please fix the bug in line 42", "2025-01-01", 123, CommentType.INLINE),
            Comment("5", "reviewer2", "Risk assessment changed", "2025-01-01", 123, CommentType.REVIEW),
            Comment("6", "reviewer2", "This needs better error handling", "2025-01-01", 123, CommentType.INLINE),
            Comment("7", "sentry", "Error reported", "2025-01-01", 123, CommentType.GENERAL)
        ]
        
        filtered = self.chain.apply(comments)
        
        # Should keep only comments 4 and 6
        assert len(filtered) == 2
        assert filtered[0].body == "Please fix the bug in line 42"
        assert filtered[1].body == "This needs better error handling"
    
    def test_reusing_chain_multiple_times(self):
        """Test chain can be reused for multiple filtering operations."""
        self.chain.add_filter(BotFilter())
        
        comments1 = [
            Comment("1", "duolingo", "Bot", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "Real", "2025-01-01", 123, CommentType.REVIEW)
        ]
        
        comments2 = [
            Comment("3", "sentry", "Error", "2025-01-01", 124, CommentType.GENERAL),
            Comment("4", "alice", "Good", "2025-01-01", 124, CommentType.REVIEW)
        ]
        
        filtered1 = self.chain.apply(comments1)
        filtered2 = self.chain.apply(comments2)
        
        assert len(filtered1) == 1
        assert len(filtered2) == 1
        assert filtered1[0].author == "reviewer"
        assert filtered2[0].author == "alice"

