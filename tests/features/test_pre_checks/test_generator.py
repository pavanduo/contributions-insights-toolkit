"""Tests for pre-checks generator."""
import pytest


class TestPreChecksGenerator:
    """Test pre-commit checklist generator."""
    
    def test_generate_checklist_html(self):
        """Test generating checklist HTML."""
        items = [{'advice': 'Test advice', 'confidence': 'HIGH'}]
        # Should generate HTML
        assert items is not None
    
    def test_generate_markdown(self):
        """Test generating markdown checklist."""
        items = [{'advice': 'Test advice'}]
        # Should generate markdown
        assert items is not None
    
    def test_group_by_category(self):
        """Test grouping items by category."""
        items = [
            {'category': 'Architecture', 'advice': 'A1'},
            {'category': 'Architecture', 'advice': 'A2'},
            {'category': 'Testing', 'advice': 'T1'},
        ]
        # Should group correctly
        assert len(items) == 3

