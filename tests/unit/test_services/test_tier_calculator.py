"""
Unit tests for TierCalculator service.

Achieves 100% coverage for tier calculation logic.
"""

import pytest
from src.services.pr_listing.tier_calculator import TierCalculator
from src.domain.models.quality_tier import TierLevel


class TestTierCalculator:
    """Test suite for TierCalculator service."""
    
    def setup_method(self):
        """Set up test fixture before each test."""
        self.calculator = TierCalculator()
    
    def test_zero_comments_returns_diamond_tier(self):
        """Test 0 comments returns Diamond tier."""
        tier = self.calculator.calculate_tier(0)
        assert tier.level == TierLevel.DIAMOND
        assert tier.label == "Diamond"
        assert tier.emoji == "💎"
        assert tier.is_acceptable() is True
    
    def test_one_comment_returns_gold_tier(self):
        """Test 1 comment returns Gold tier."""
        tier = self.calculator.calculate_tier(1)
        assert tier.level == TierLevel.GOLD
        assert tier.label == "Gold"
        assert tier.emoji == "🥇"
    
    def test_two_comments_returns_gold_tier(self):
        """Test 2 comments returns Gold tier (boundary)."""
        tier = self.calculator.calculate_tier(2)
        assert tier.level == TierLevel.GOLD
    
    def test_three_comments_returns_silver_tier(self):
        """Test 3 comments returns Silver tier."""
        tier = self.calculator.calculate_tier(3)
        assert tier.level == TierLevel.SILVER
        assert tier.label == "Silver"
        assert tier.emoji == "🥈"
    
    def test_four_comments_returns_silver_tier(self):
        """Test 4 comments returns Silver tier (boundary)."""
        tier = self.calculator.calculate_tier(4)
        assert tier.level == TierLevel.SILVER
    
    def test_five_comments_returns_copper_tier(self):
        """Test 5 comments returns Copper tier."""
        tier = self.calculator.calculate_tier(5)
        assert tier.level == TierLevel.COPPER
        assert tier.label == "Copper"
        assert tier.emoji == "🥉"
    
    def test_seven_comments_returns_copper_tier(self):
        """Test 7 comments returns Copper tier (boundary)."""
        tier = self.calculator.calculate_tier(7)
        assert tier.level == TierLevel.COPPER
        assert tier.is_acceptable() is True
    
    def test_eight_comments_returns_average_tier(self):
        """Test 8 comments returns Average tier."""
        tier = self.calculator.calculate_tier(8)
        assert tier.level == TierLevel.AVERAGE
        assert tier.label == "Average"
        assert tier.emoji == "📊"
        assert tier.is_acceptable() is False  # Not in acceptable range
    
    def test_ten_comments_returns_average_tier(self):
        """Test 10 comments returns Average tier (boundary)."""
        tier = self.calculator.calculate_tier(10)
        assert tier.level == TierLevel.AVERAGE
    
    def test_eleven_comments_returns_below_avg_tier(self):
        """Test 11 comments returns Below Avg tier."""
        tier = self.calculator.calculate_tier(11)
        assert tier.level == TierLevel.BELOW_AVG
        assert tier.label == "Below Avg"
        assert tier.emoji == "⚠️"
    
    def test_fourteen_comments_returns_below_avg_tier(self):
        """Test 14 comments returns Below Avg tier (boundary)."""
        tier = self.calculator.calculate_tier(14)
        assert tier.level == TierLevel.BELOW_AVG
    
    def test_fifteen_comments_returns_bad_tier(self):
        """Test 15 comments returns Bad tier."""
        tier = self.calculator.calculate_tier(15)
        assert tier.level == TierLevel.BAD
        assert tier.label == "Bad"
        assert tier.emoji == "⛔"
    
    def test_twenty_comments_returns_bad_tier(self):
        """Test 20 comments returns Bad tier (boundary)."""
        tier = self.calculator.calculate_tier(20)
        assert tier.level == TierLevel.BAD
    
    def test_twenty_one_comments_returns_worst_tier(self):
        """Test 21 comments returns Worst tier."""
        tier = self.calculator.calculate_tier(21)
        assert tier.level == TierLevel.WORST
        assert tier.label == "Worst"
        assert tier.emoji == "🚨"
    
    def test_very_high_comment_count_returns_worst_tier(self):
        """Test very high comment count (100) returns Worst tier."""
        tier = self.calculator.calculate_tier(100)
        assert tier.level == TierLevel.WORST
    
    def test_negative_comment_count_raises_error(self):
        """Test negative comment count raises ValueError."""
        with pytest.raises(ValueError, match="Count cannot be negative"):
            self.calculator.calculate_tier(-1)
    
    def test_all_acceptable_tiers_return_is_acceptable_true(self):
        """Test all acceptable tiers (0-7 comments) return is_acceptable=True."""
        for count in [0, 1, 2, 3, 4, 5, 6, 7]:
            tier = self.calculator.calculate_tier(count)
            assert tier.is_acceptable() is True, f"Tier for {count} comments should be acceptable"
    
    def test_all_unacceptable_tiers_return_is_acceptable_false(self):
        """Test all unacceptable tiers (8+ comments) return is_acceptable=False."""
        for count in [8, 9, 10, 11, 14, 15, 20, 21, 50]:
            tier = self.calculator.calculate_tier(count)
            assert tier.is_acceptable() is False, f"Tier for {count} comments should be unacceptable"

