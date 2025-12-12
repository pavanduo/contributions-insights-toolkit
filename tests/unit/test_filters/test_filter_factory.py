"""
Unit tests for FilterFactory (OCP design).

Tests data-driven filter creation.
"""

import pytest
from src.filters.filter_factory import FilterFactory
from src.domain.models.comment import Comment, CommentType


class TestFilterFactory:
    """Test suite for FilterFactory."""
    
    def test_create_bot_filter(self):
        """Test creating bot filter from factory."""
        bot_filter = FilterFactory.create('bot')
        
        assert bot_filter.get_filter_name() == 'BotFilter'
        
        comments = [
            Comment("1", "duolingo", "text", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "reviewer", "text", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = bot_filter.filter(comments)
        assert len(filtered) == 1
        assert filtered[0].author == "reviewer"
    
    def test_create_pattern_filter(self):
        """Test creating pattern filter from factory."""
        pattern_filter = FilterFactory.create('pattern')
        
        assert pattern_filter.get_filter_name() == 'PatternFilter'
        
        comments = [
            Comment("1", "user", "seems legit", "2025-01-01", 123, CommentType.REVIEW),
            Comment("2", "user", "real feedback", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = pattern_filter.filter(comments)
        assert len(filtered) == 1
        assert filtered[0].body == "real feedback"
    
    def test_create_ai_filter(self):
        """Test creating AI filter from factory."""
        ai_filter = FilterFactory.create('ai')
        
        assert ai_filter.get_filter_name() == 'AIFilter'
        
        comments = [
            Comment("1", "graphite-app", "text", "2025-01-01", 123, CommentType.INLINE),
            Comment("2", "reviewer", "text", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = ai_filter.filter(comments)
        assert len(filtered) == 1
        assert filtered[0].author == "reviewer"
    
    def test_create_unknown_filter_raises_error(self):
        """Test creating unknown filter raises error."""
        with pytest.raises(ValueError, match="Unknown filter"):
            FilterFactory.create('unknown')
    
    def test_create_standard_chain(self):
        """Test creating standard filter chain."""
        filters = FilterFactory.create_standard_chain()
        
        assert len(filters) == 2
        assert filters[0].get_filter_name() == 'BotFilter'
        assert filters[1].get_filter_name() == 'PatternFilter'
    
    def test_standard_chain_filters_correctly(self):
        """Test standard chain filters both bots and patterns."""
        filters = FilterFactory.create_standard_chain()
        
        comments = [
            Comment("1", "duolingo", "text", "2025-01-01", 123, CommentType.GENERAL),
            Comment("2", "user", "seems legit", "2025-01-01", 123, CommentType.REVIEW),
            Comment("3", "user", "real feedback", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        # Apply filters in sequence
        result = comments
        for f in filters:
            result = f.filter(result)
        
        assert len(result) == 1
        assert result[0].body == "real feedback"
    
    def test_ocp_extend_with_new_filter_config(self):
        """
        Test OCP: Add new filter without modifying code.
        
        Demonstrates extensibility via configuration.
        """
        # Simulate adding new filter to registry
        from src.filters.filter_factory import FILTER_CONFIGS
        
        # Add custom filter configuration
        FILTER_CONFIGS['custom'] = {
            'name': 'CustomFilter',
            'patterns': ['test-pattern'],
            'extractor': lambda c: c.body,
        }
        
        # Create filter from new config
        custom_filter = FilterFactory.create('custom')
        
        assert custom_filter.get_filter_name() == 'CustomFilter'
        
        comments = [
            Comment("1", "user", "test-pattern here", "2025-01-01", 123, CommentType.REVIEW),
            Comment("2", "user", "normal comment", "2025-01-01", 123, CommentType.REVIEW),
        ]
        
        filtered = custom_filter.filter(comments)
        assert len(filtered) == 1
        assert filtered[0].body == "normal comment"
        
        # Cleanup
        del FILTER_CONFIGS['custom']

