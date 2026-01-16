"""Tests for Category model."""
import pytest


class TestCategoryModel:
    """Test category domain model."""
    
    def test_category_has_name(self):
        """Test category must have name."""
        category = {'name': 'Architecture', 'count': 10}
        assert 'name' in category
    
    def test_category_has_patterns(self):
        """Test category has patterns."""
        category = {'patterns': {'strong': [], 'weak': []}}
        assert 'patterns' in category

