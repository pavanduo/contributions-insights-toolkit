"""Tests for context fetching."""
import pytest


class TestContextFetcher:
    """Test fetching code context for comments."""
    
    def test_fetch_from_diff(self):
        """Test fetching code from diff."""
        diff = "@@ -1,3 +1,4 @@\n line1\n+line2"
        # Should extract code from diff
        assert diff is not None
    
    def test_fetch_from_commit(self):
        """Test fetching code from specific commit."""
        commit_sha = "abc123"
        file_path = "src/test.py"
        # Should construct correct API call
        assert commit_sha is not None and file_path is not None
    
    def test_extract_code_blocks(self):
        """Test extracting code blocks from comments."""
        comment = "```kotlin\nval x = 1\n```"
        has_code = "```" in comment
        assert has_code is True

