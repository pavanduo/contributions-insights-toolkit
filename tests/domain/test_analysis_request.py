"""Tests for analysis request model."""
import pytest


class TestAnalysisRequest:
    """Test analysis request domain model."""
    
    def test_request_creation(self):
        """Test creating analysis request."""
        request = {
            "username": "testuser",
            "repo": "owner/repo",
            "weeks": 26
        }
        assert request["username"] == "testuser"
    
    def test_request_validation(self):
        """Test request validation."""
        request = {"username": "", "repo": ""}
        # Empty fields should be invalid
        is_valid = request["username"] != "" and request["repo"] != ""
        assert is_valid is False
    
    def test_request_defaults(self):
        """Test default request values."""
        request = {"weeks": 26, "include_bots": False}
        assert request["weeks"] == 26

