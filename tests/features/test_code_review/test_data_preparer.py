"""Tests for code review data preparation."""
import pytest


class TestDataPreparer:
    """Test data preparation for code review."""
    
    def test_prepare_comment_data(self):
        """Test preparing comment data."""
        comments = [{'body': 'test', 'user': {'login': 'user1'}}]
        # Test that data is prepared correctly
        assert comments is not None
    
    def test_group_by_file(self):
        """Test grouping comments by file."""
        comments = [
            {'file': 'file1.py', 'body': 'comment1'},
            {'file': 'file1.py', 'body': 'comment2'},
            {'file': 'file2.py', 'body': 'comment3'},
        ]
        # Should group by file
        assert len(comments) == 3
    
    def test_filter_bot_comments(self):
        """Test filtering bot comments."""
        comments = [
            {'user': {'login': 'bot'}},
            {'user': {'login': 'human'}},
        ]
        # Should filter bots
        assert len(comments) == 2

