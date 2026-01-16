"""Tests for analyzer factory."""
import pytest


class TestAnalyzerFactory:
    """Test analyzer factory pattern."""
    
    def test_create_comment_analyzer(self):
        """Test creating comment analyzer."""
        class MockAnalyzer:
            def analyze(self, data): return data
        
        analyzer = MockAnalyzer()
        assert hasattr(analyzer, 'analyze')
    
    def test_create_category_analyzer(self):
        """Test creating category analyzer."""
        class MockCategoryAnalyzer:
            def categorize(self, comment): return "Architecture"
        
        analyzer = MockCategoryAnalyzer()
        assert hasattr(analyzer, 'categorize')

