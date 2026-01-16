"""Tests for PR domain model."""
import pytest
from src.domain.models.pr import PR


class TestPRModel:
    """Test PR domain model."""
    
    def test_pr_creation(self):
        """Test creating a PR model."""
        pr = PR(number=123, title="Test PR", author="testuser")
        assert pr.number == 123
        assert pr.title == "Test PR"
        assert pr.author == "testuser"
    
    def test_pr_validation(self):
        """Test PR validation."""
        with pytest.raises((ValueError, TypeError)):
            PR(number=-1, title="", author="")
    
    def test_pr_string_representation(self):
        """Test PR string representation."""
        pr = PR(number=123, title="Test", author="user")
        str_repr = str(pr)
        assert "123" in str_repr or "Test" in str_repr

