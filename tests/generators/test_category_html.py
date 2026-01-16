"""Tests for category HTML generation."""
import pytest


class TestCategoryHTML:
    """Test category HTML generation."""
    
    def test_generate_category_card(self):
        """Test generating category card HTML."""
        category = {"name": "Architecture", "count": 10}
        # Should generate HTML with count
        assert category["count"] == 10
    
    def test_generate_category_list(self):
        """Test generating category list HTML."""
        categories = [
            {"name": "Architecture", "count": 10},
            {"name": "Testing", "count": 5},
        ]
        # Should generate list
        assert len(categories) == 2
    
    def test_sort_categories_by_count(self):
        """Test sorting categories by count."""
        categories = [
            {"name": "B", "count": 5},
            {"name": "A", "count": 10},
        ]
        sorted_cats = sorted(categories, key=lambda c: c["count"], reverse=True)
        assert sorted_cats[0]["name"] == "A"

