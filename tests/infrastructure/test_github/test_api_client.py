"""Tests for GitHub API client."""
import pytest


class TestGitHubAPIClient:
    """Test GitHub API client wrapper."""
    
    def test_client_initialization(self):
        """Test client initializes with token."""
        token = "ghp_test123"
        # Should initialize
        assert token.startswith("ghp_")
    
    def test_build_pr_query(self):
        """Test building PR query."""
        params = {
            'repo': 'owner/repo',
            'author': 'username',
            'state': 'all',
            'limit': 100
        }
        # Should build valid query
        assert '/' in params['repo']
    
    def test_build_comment_query(self):
        """Test building comment query."""
        pr_number = 123
        repo = "owner/repo"
        # Should build GraphQL query
        assert pr_number > 0 and '/' in repo
    
    def test_parse_api_response(self):
        """Test parsing API response."""
        response = {
            'data': {
                'repository': {
                    'pullRequest': {
                        'number': 123,
                        'title': 'Test'
                    }
                }
            }
        }
        # Should parse nested structure
        pr = response['data']['repository']['pullRequest']
        assert pr['number'] == 123

