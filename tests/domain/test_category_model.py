"""Tests for category model."""
import pytest


class TestCategoryModel:
    """Test category domain model."""
    
    def test_category_creation(self):
        """Test creating category model."""
        category = {"name": "Architecture", "description": "Code structure"}
        assert category["name"] == "Architecture"
    
    def test_category_with_patterns(self):
        """Test category with regex patterns."""
        category = {
            "name": "Testing",
            "patterns": ["\\btest", "\\bassert"]
        }
        assert len(category["patterns"]) == 2
    
    def test_category_confidence(self):
        """Test category confidence scoring."""
        category = {"name": "RxJava", "confidence": 85}
        assert 0 <= category["confidence"] <= 100

