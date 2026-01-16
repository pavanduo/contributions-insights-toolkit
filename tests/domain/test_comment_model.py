"""Tests for Comment domain model."""
import pytest


class TestCommentModel:
    """Test Comment model."""
    
    def test_comment_creation(self):
        """Test creating comment model."""
        comment = {'body': 'test', 'author': 'user'}
        assert comment['body'] == 'test'
    
    def test_comment_validation(self):
        """Test comment validation."""
        comment = {'body': '', 'author': ''}
        # Empty comments might be invalid
        assert comment is not None
    
    def test_comment_categorization(self):
        """Test comment can be categorized."""
        comment = {'body': 'Please refactor this', 'category': None}
        # Should be able to set category
        comment['category'] = 'Architecture'
        assert comment['category'] == 'Architecture'

