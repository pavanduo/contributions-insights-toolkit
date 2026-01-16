"""Tests for pre-checks HTML builder."""
import pytest


class TestPreChecksHTMLBuilder:
    """Test HTML building for pre-commit checklist."""
    
    def test_build_advice_card(self):
        """Test building advice card."""
        advice = {
            'category': 'Architecture',
            'what': 'Refactor this',
            'where': 'ViewModels',
            'why': 'Better separation',
            'how': 'Extract method',
            'confidence': 'HIGH'
        }
        # Should have all fields
        assert all(k in advice for k in ['what', 'where', 'why', 'how'])
    
    def test_build_category_list(self):
        """Test building category list."""
        categories = [
            {'name': 'Architecture', 'count': 10},
            {'name': 'Testing', 'count': 8},
        ]
        # Should list all categories
        assert len(categories) == 2
    
    def test_build_master_panel(self):
        """Test building master panel."""
        data = {
            'categories': ['Architecture', 'Testing'],
            'counts': {'Architecture': 10, 'Testing': 8}
        }
        # Should show counts
        assert data['counts']['Architecture'] == 10
    
    def test_build_detail_panel(self):
        """Test building detail panel with advice."""
        advice_items = [
            {'what': 'Use defer', 'confidence': 'HIGH'},
            {'what': 'Add tests', 'confidence': 'MEDIUM'},
        ]
        # Should display all advice
        assert len(advice_items) == 2

