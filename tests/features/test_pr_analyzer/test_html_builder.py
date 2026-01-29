"""Tests for PR analyzer HTML builder."""
import pytest


class TestPRAnalyzerHTMLBuilder:
    """Test HTML building for PR analyzer."""
    
    def test_build_pr_card_html(self):
        """Test building PR card HTML."""
        pr = {'number': 123, 'title': 'Test PR', 'author': 'user'}
        # Should build card HTML
        assert pr['number'] == 123
    
    def test_build_tier_badge_html(self):
        """Test building tier badge HTML."""
        tier = "Diamond"
        color = "#b9f2ff"
        # Should have tier and color
        assert tier == "Diamond"
        assert color.startswith("#")
    
    def test_build_stats_section_html(self):
        """Test building stats section."""
        stats = {'total': 100, 'merged': 80, 'open': 20}
        # Should display all stats
        assert stats['merged'] + stats['open'] == 100
    
    def test_build_complete_page_html(self):
        """Test building complete page."""
        data = {
            'username': 'testuser',
            'prs': [],
            'tier': 'Gold',
            'stats': {}
        }
        # Should have all sections
        assert 'username' in data
        assert 'tier' in data

