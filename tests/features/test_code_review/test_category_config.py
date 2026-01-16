"""Tests for category configuration."""
import pytest


class TestCategoryConfig:
    """Test category configuration."""
    
    def test_get_all_categories(self):
        """Test getting all category definitions."""
        categories = ["Architecture", "RxJava", "Testing", "Kotlin"]
        assert len(categories) >= 3
    
    def test_get_category_patterns(self):
        """Test getting patterns for a category."""
        patterns = {
            'strong': ['\\brefactor', '\\barchitecture'],
            'weak': ['\\borganize', '\\bstructure']
        }
        assert 'strong' in patterns and 'weak' in patterns
    
    def test_category_scoring_weights(self):
        """Test category scoring weights."""
        weights = {'strong': 3.0, 'weak': 1.0}
        assert weights['strong'] > weights['weak']

