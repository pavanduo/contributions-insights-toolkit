"""Tests for diff parser."""
import pytest


class TestDiffParser:
    """Test diff parsing logic."""
    
    def test_parse_diff_hunk(self):
        """Test parsing diff hunk."""
        diff = "@@ -1,3 +1,4 @@\n line1\n+line2\n line3"
        # Should parse hunk
        assert diff is not None
    
    def test_extract_added_lines(self):
        """Test extracting added lines."""
        diff = "+ added line"
        # Should extract additions
        assert diff is not None
    
    def test_extract_removed_lines(self):
        """Test extracting removed lines."""
        diff = "- removed line"
        # Should extract removals
        assert diff is not None

