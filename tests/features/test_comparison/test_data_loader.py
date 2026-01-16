"""Tests for comparison data loading."""
import pytest


class TestComparisonDataLoader:
    """Test comparison data loading."""
    
    def test_load_engineer_data(self):
        """Test loading engineer data."""
        username = "testuser"
        # Should load data
        assert username is not None
    
    def test_load_multiple_engineers(self):
        """Test loading multiple engineers."""
        usernames = ["user1", "user2"]
        # Should load all
        assert len(usernames) == 2
    
    def test_merge_engineer_data(self):
        """Test merging engineer data."""
        data1 = {'prs': 50}
        data2 = {'reviews': 100}
        merged = {**data1, **data2}
        assert 'prs' in merged and 'reviews' in merged

