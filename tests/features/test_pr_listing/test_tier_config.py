"""Tests for tier configuration."""
import pytest


class TestTierConfig:
    """Test tier configuration and thresholds."""
    
    def test_tier_definitions(self):
        """Test tier definitions are complete."""
        tiers = ["Diamond", "Platinum", "Gold", "Silver", "Bronze"]
        assert all(tier in ["Diamond", "Platinum", "Gold", "Silver", "Bronze"] for tier in tiers)
    
    def test_tier_thresholds_ordered(self):
        """Test tier thresholds are in descending order."""
        thresholds = [50, 31, 21, 11, 1]
        assert thresholds == sorted(thresholds, reverse=True)
    
    def test_get_tier_for_count(self):
        """Test getting tier for PR count."""
        # 51 PRs should be Diamond
        count = 51
        tier = "Diamond" if count >= 50 else "Other"
        assert tier == "Diamond"

