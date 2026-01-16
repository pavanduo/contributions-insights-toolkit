"""Tests for PR tier calculation."""
import pytest
from src.features.pr_listing.services.tier_calculator import calculate_tier, get_tier_name


class TestTierCalculator:
    """Test tier calculation logic."""
    
    def test_diamond_tier(self):
        """Test Diamond tier (>50 PRs)."""
        assert calculate_tier(51) == "Diamond"
        assert calculate_tier(100) == "Diamond"
        assert calculate_tier(50) == "Diamond"
    
    def test_platinum_tier(self):
        """Test Platinum tier (31-49 PRs)."""
        assert calculate_tier(49) == "Platinum"
        assert calculate_tier(31) == "Platinum"
    
    def test_gold_tier(self):
        """Test Gold tier (21-30 PRs)."""
        assert calculate_tier(30) == "Gold"
        assert calculate_tier(21) == "Gold"
    
    def test_silver_tier(self):
        """Test Silver tier (11-20 PRs)."""
        assert calculate_tier(20) == "Silver"
        assert calculate_tier(11) == "Silver"
    
    def test_bronze_tier(self):
        """Test Bronze tier (1-10 PRs)."""
        assert calculate_tier(10) == "Bronze"
        assert calculate_tier(1) == "Bronze"
    
    def test_inactive_tier(self):
        """Test Inactive tier (0 PRs)."""
        assert calculate_tier(0) == "Inactive"
    
    def test_negative_prs(self):
        """Test handling of negative PR counts."""
        with pytest.raises(ValueError):
            calculate_tier(-1)
    
    def test_get_tier_name_consistency(self):
        """Test tier name retrieval is consistent."""
        for pr_count in [0, 5, 15, 25, 40, 60]:
            tier = calculate_tier(pr_count)
            assert tier == get_tier_name(pr_count)
