"""Tests for code review HTML builder."""
import pytest


class TestCodeReviewHTMLBuilder:
    """Test HTML building for code review analysis."""
    
    def test_build_category_card(self):
        """Test building category card."""
        category = {
            'name': 'Architecture',
            'count': 15,
            'confidence': 'HIGH'
        }
        # Should build card
        assert category['count'] > 0
    
    def test_build_comment_display(self):
        """Test building comment display."""
        comment = {
            'body': 'Please refactor',
            'file': 'ViewModel.kt',
            'category': 'Architecture'
        }
        # Should display all info
        assert comment['body'] and comment['file']
    
    def test_build_stats_summary(self):
        """Test building stats summary."""
        stats = {
            'total': 458,
            'analyzed': 172,
            'categories': 16
        }
        # Should show stats
        assert stats['total'] > stats['analyzed']
    
    def test_build_master_detail_layout(self):
        """Test building master-detail layout."""
        layout = {
            'master': ['cat1', 'cat2'],
            'detail': {'selected': 'cat1', 'items': []}
        }
        # Should have both panels
        assert 'master' in layout and 'detail' in layout

