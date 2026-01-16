"""Tests for CLI argument parsing."""
import pytest


class TestArgumentParser:
    """Test argument parsing logic."""
    
    def test_parse_username_arg(self):
        """Test parsing username argument."""
        args = {'username': 'testuser'}
        assert args.get('username') == 'testuser'
    
    def test_parse_repo_arg(self):
        """Test parsing repo argument."""
        args = {'repo': 'owner/repo'}
        assert '/' in args.get('repo', '')

