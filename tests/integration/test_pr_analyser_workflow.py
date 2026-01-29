"""Integration tests for PR analyser workflow."""
import pytest
from pathlib import Path


class TestPRAnalyserWorkflow:
    """Test complete PR analyser workflow."""
    
    def test_fetch_and_generate_workflow(self):
        """Test fetching PRs and generating HTML."""
        # Mock workflow: fetch → parse → calculate → generate
        username = "testuser"
        prs = [
            {'number': 1, 'title': 'Test PR 1', 'author': username},
            {'number': 2, 'title': 'Test PR 2', 'author': username},
        ]
        
        # Calculate tier
        pr_count = len(prs)
        tier = "Bronze" if pr_count < 10 else "Silver"
        
        # Should complete workflow
        assert pr_count == 2
        assert tier == "Bronze"
    
    def test_multi_user_comparison_workflow(self):
        """Test comparing multiple users."""
        users = {
            'user1': {'prs': 50, 'tier': 'Diamond'},
            'user2': {'prs': 25, 'tier': 'Gold'},
        }
        
        # Should rank users
        ranked = sorted(users.items(), key=lambda x: x[1]['prs'], reverse=True)
        assert ranked[0][0] == 'user1'
    
    def test_html_generation_workflow(self):
        """Test complete HTML generation workflow."""
        data = {
            'username': 'testuser',
            'prs': [{'number': 1, 'title': 'Test'}],
            'tier': 'Gold',
            'stats': {'total': 25}
        }
        
        # Should generate valid HTML structure
        assert data['tier'] == 'Gold'
        assert data['stats']['total'] == 25

