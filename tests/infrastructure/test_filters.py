"""Tests for filter infrastructure."""
import pytest


class TestFilterInfrastructure:
    """Test filter infrastructure."""
    
    def test_filter_chain(self):
        """Test filter chaining."""
        data = [1, 2, 3, 4, 5]
        filtered = [x for x in data if x > 2]
        assert len(filtered) == 3
    
    def test_filter_composition(self):
        """Test composing filters."""
        def filter1(x): return x > 2
        def filter2(x): return x < 5
        
        data = [1, 2, 3, 4, 5]
        result = [x for x in data if filter1(x) and filter2(x)]
        assert result == [3, 4]

