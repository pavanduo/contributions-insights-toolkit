"""Tests for code review category confidence scoring."""
import pytest
from src.features.code_review.generators.confidence_scorer import (
    calculate_confidence,
    get_confidence_level,
    adjust_confidence
)


class TestConfidenceScoring:
    """Test confidence scoring for code review categories."""
    
    def test_high_confidence(self):
        """Test high confidence calculation."""
        # Strong patterns, clear context
        score = calculate_confidence(strong_matches=3, weak_matches=2, context_length=500)
        assert score >= 80
        assert get_confidence_level(score) == "HIGH"
    
    def test_medium_confidence(self):
        """Test medium confidence calculation."""
        # Mix of patterns, moderate context
        score = calculate_confidence(strong_matches=1, weak_matches=3, context_length=200)
        assert 40 <= score < 80
        assert get_confidence_level(score) == "MEDIUM"
    
    def test_low_confidence(self):
        """Test low confidence calculation."""
        # Few patterns, limited context
        score = calculate_confidence(strong_matches=0, weak_matches=1, context_length=50)
        assert score < 40
        assert get_confidence_level(score) == "LOW"
    
    def test_no_matches(self):
        """Test confidence with no pattern matches."""
        score = calculate_confidence(strong_matches=0, weak_matches=0, context_length=100)
        assert score == 0
        assert get_confidence_level(score) == "NONE"
    
    def test_confidence_adjustment_boost(self):
        """Test confidence boost adjustment."""
        original = 50
        adjusted = adjust_confidence(original, boost=True, factor=1.2)
        assert adjusted > original
        assert adjusted <= 100
    
    def test_confidence_adjustment_penalty(self):
        """Test confidence penalty adjustment."""
        original = 50
        adjusted = adjust_confidence(original, boost=False, factor=0.8)
        assert adjusted < original
        assert adjusted >= 0
    
    def test_confidence_bounds(self):
        """Test confidence scores stay within 0-100."""
        score = calculate_confidence(strong_matches=10, weak_matches=10, context_length=10000)
        assert 0 <= score <= 100
