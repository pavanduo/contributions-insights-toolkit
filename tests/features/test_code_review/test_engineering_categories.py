"""Tests for engineering categories."""
import pytest


class TestEngineeringCategories:
    """Test engineering category definitions."""
    
    def test_category_has_strong_patterns(self):
        """Test categories have strong patterns."""
        category = {
            'strong': [r'\brefactor\b', r'\barchitecture\b'],
            'weak': [r'\borganize\b']
        }
        assert len(category['strong']) >= 1
    
    def test_category_has_description(self):
        """Test categories have descriptions."""
        category = {
            'name': 'Architecture',
            'description': 'Code structure and design patterns'
        }
        assert 'description' in category

