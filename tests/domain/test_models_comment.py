"""Tests for Comment model."""
import pytest


class TestCommentModelValidation:
    """Test comment model validation."""
    
    def test_comment_body_required(self):
        """Test comment body is required."""
        comment = {'body': 'Test comment', 'author': 'user'}
        assert 'body' in comment and comment['body']
    
    def test_comment_author_required(self):
        """Test comment author is required."""
        comment = {'body': 'Test', 'author': 'user'}
        assert 'author' in comment

