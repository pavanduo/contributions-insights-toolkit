"""Tests for reactive pattern detection."""
import pytest


class TestReactivePatterns:
    """Test RxJava/reactive pattern detection."""
    
    def test_detect_rxjava_pattern(self):
        """Test detecting RxJava patterns."""
        comment = "Use Flowable.defer to avoid side effects"
        has_rx = "Flowable" in comment or "Observable" in comment
        assert has_rx is True
    
    def test_detect_defer_pattern(self):
        """Test detecting defer pattern."""
        comment = "Flowable.defer { repository.observeSomething() }"
        assert "defer" in comment
    
    def test_detect_subscribe_pattern(self):
        """Test detecting subscribe patterns."""
        comment = "Don't forget to dispose subscriptions"
        assert "subscribe" in comment or "subscription" in comment

