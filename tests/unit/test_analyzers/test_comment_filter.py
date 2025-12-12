"""
Tests for CommentFilter
"""

import pytest
from src.analyzers.comment_filter import CommentFilter


class TestCommentFilter:
    """Test comment filtering logic."""
    
    def test_filter_ignored_author(self):
        """Should filter comments from ignored authors."""
        comment_filter = CommentFilter(ignored_authors=['duolingo-jenkins'])
        
        comment = {'author': 'duolingo-jenkins', 'body': 'Test comment'}
        assert comment_filter.is_ignored(comment) is True
    
    def test_keep_valid_author(self):
        """Should keep comments from valid authors."""
        comment_filter = CommentFilter(ignored_authors=['bot'])
        
        comment = {'author': 'pavanduo', 'body': 'Test comment'}
        assert comment_filter.is_ignored(comment) is False
    
    def test_filter_ai_reviewers(self):
        """Should filter AI reviewers when enabled."""
        comment_filter = CommentFilter(filter_ai_reviewers=True)
        
        graphite_comment = {'author': 'graphite-app', 'body': 'AI review'}
        copilot_comment = {'author': 'github-copilot', 'body': 'AI review'}
        
        assert comment_filter.is_ignored(graphite_comment) is True
        assert comment_filter.is_ignored(copilot_comment) is True
    
    def test_keep_ai_when_disabled(self):
        """Should keep AI reviewers when filtering disabled."""
        comment_filter = CommentFilter(filter_ai_reviewers=False)
        
        comment = {'author': 'graphite-app', 'body': 'AI review'}
        assert comment_filter.is_ignored(comment) is False
    
    def test_filter_pattern(self):
        """Should filter comments matching patterns."""
        comment_filter = CommentFilter(ignored_patterns=[r'seems legit\s*$'])
        
        comment = {'author': 'reviewer', 'body': 'This seems legit'}
        assert comment_filter.is_ignored(comment) is True
    
    def test_filter_empty_body(self):
        """Should filter empty comments."""
        comment_filter = CommentFilter()
        
        assert comment_filter.is_ignored({'author': 'user', 'body': ''}) is True
        assert comment_filter.is_ignored({'author': 'user', 'body': '   '}) is True
        assert comment_filter.is_ignored({'author': 'user', 'body': None}) is True
    
    def test_filter_comments_batch(self):
        """Should correctly separate valid and ignored."""
        comment_filter = CommentFilter(
            ignored_authors=['bot'],
            ignored_patterns=[r'seems legit']
        )
        
        comments = [
            {'author': 'pavanduo', 'body': 'Good catch!'},
            {'author': 'bot', 'body': 'Automated message'},
            {'author': 'reviewer', 'body': 'seems legit'},
            {'author': 'user2', 'body': 'Please fix this'},
            {'author': 'user3', 'body': ''}
        ]
        
        result = comment_filter.filter_comments(comments)
        
        assert len(result['valid']) == 2
        assert len(result['ignored']) == 3
        
        # Check valid comments
        assert result['valid'][0]['author'] == 'pavanduo'
        assert result['valid'][1]['author'] == 'user2'
    
    def test_case_insensitive_author(self):
        """Author filtering should be case insensitive."""
        comment_filter = CommentFilter(ignored_authors=['BOT'])
        
        comment = {'author': 'bot-user', 'body': 'Test'}
        assert comment_filter.is_ignored(comment) is True
    
    def test_case_insensitive_pattern(self):
        """Pattern matching should be case insensitive."""
        comment_filter = CommentFilter(ignored_patterns=[r'automated'])
        
        comment = {'author': 'user', 'body': 'This is AUTOMATED'}
        assert comment_filter.is_ignored(comment) is True
    
    def test_multiple_patterns(self):
        """Should handle multiple patterns."""
        comment_filter = CommentFilter(ignored_patterns=[
            r'seems legit',
            r'removing myself',
            r'patch deadline'
        ])
        
        c1 = {'author': 'u', 'body': 'This seems legit'}
        c2 = {'author': 'u', 'body': 'removing myself from review'}
        c3 = {'author': 'u', 'body': 'we are past the patch deadline'}
        
        assert comment_filter.is_ignored(c1) is True
        assert comment_filter.is_ignored(c2) is True
        assert comment_filter.is_ignored(c3) is True
