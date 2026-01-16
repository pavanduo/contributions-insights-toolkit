"""Tests for pattern matching in code review."""
import pytest


class TestPatternMatcher:
    """Test regex pattern matching for categorization."""
    
    def test_match_strong_pattern(self):
        """Test matching strong patterns."""
        import re
        comment = "Please refactor this method"
        pattern = r'\brefactor\b'
        assert re.search(pattern, comment, re.IGNORECASE)
    
    def test_match_weak_pattern(self):
        """Test matching weak patterns."""
        import re
        comment = "This could be organized better"
        pattern = r'\borganize\b'
        assert re.search(pattern, comment, re.IGNORECASE)
    
    def test_match_multiple_patterns(self):
        """Test matching multiple patterns."""
        import re
        comment = "Refactor and organize this architecture"
        patterns = [r'\brefactor\b', r'\borganize\b', r'\barchitecture\b']
        matches = sum(1 for p in patterns if re.search(p, comment, re.IGNORECASE))
        assert matches == 3

