"""
Tests for ValidationService
"""

import pytest
from src.services.validation import ValidationService


class TestValidateUsername:
    """Test username validation."""
    
    def test_valid_username(self):
        """Valid username should pass."""
        is_valid, error = ValidationService.validate_username("pavanduo")
        assert is_valid is True
        assert error is None
    
    def test_username_with_hyphen(self):
        """Username with hyphens should pass."""
        is_valid, error = ValidationService.validate_username("pavan-duo")
        assert is_valid is True
        assert error is None
    
    def test_empty_username(self):
        """Empty username should fail."""
        is_valid, error = ValidationService.validate_username("")
        assert is_valid is False
        assert "cannot be empty" in error
    
    def test_username_too_long(self):
        """Username over 39 chars should fail."""
        long_name = "a" * 40
        is_valid, error = ValidationService.validate_username(long_name)
        assert is_valid is False
        assert "too long" in error
    
    def test_username_invalid_chars(self):
        """Username with invalid chars should fail."""
        is_valid, error = ValidationService.validate_username("pavan@duo")
        assert is_valid is False
        assert "alphanumeric" in error
    
    def test_username_starting_hyphen(self):
        """Username starting with hyphen should fail."""
        is_valid, error = ValidationService.validate_username("-pavanduo")
        assert is_valid is False
        assert "cannot start" in error


class TestValidateDate:
    """Test date validation."""
    
    def test_valid_date(self):
        """Valid YYYY-MM-DD should pass."""
        is_valid, error = ValidationService.validate_date("2024-06-09")
        assert is_valid is True
        assert error is None
    
    def test_empty_date(self):
        """Empty date should fail."""
        is_valid, error = ValidationService.validate_date("")
        assert is_valid is False
        assert "cannot be empty" in error
    
    def test_invalid_format(self):
        """Invalid format should fail."""
        is_valid, error = ValidationService.validate_date("06/09/2024")
        assert is_valid is False
        assert "Invalid date format" in error
    
    def test_invalid_date(self):
        """Invalid date should fail."""
        is_valid, error = ValidationService.validate_date("2024-13-45")
        assert is_valid is False
        assert "Invalid date format" in error


class TestValidateRepo:
    """Test repository validation."""
    
    def test_valid_repo(self):
        """Valid owner/repo should pass."""
        is_valid, error = ValidationService.validate_repo("duolingo/duolingo-android")
        assert is_valid is True
        assert error is None
    
    def test_empty_repo(self):
        """Empty repo should fail."""
        is_valid, error = ValidationService.validate_repo("")
        assert is_valid is False
        assert "cannot be empty" in error
    
    def test_missing_slash(self):
        """Missing slash should fail."""
        is_valid, error = ValidationService.validate_repo("duolingo")
        assert is_valid is False
        assert "owner/repo" in error
    
    def test_empty_owner(self):
        """Empty owner should fail."""
        is_valid, error = ValidationService.validate_repo("/duolingo-android")
        assert is_valid is False
        assert "owner and repository" in error


class TestValidateEmail:
    """Test email validation."""
    
    def test_valid_email(self):
        """Valid email should pass."""
        is_valid, error = ValidationService.validate_email("pavan@duolingo.com")
        assert is_valid is True
        assert error is None
    
    def test_empty_email(self):
        """Empty email should fail."""
        is_valid, error = ValidationService.validate_email("")
        assert is_valid is False
        assert "cannot be empty" in error
    
    def test_invalid_email(self):
        """Invalid email format should fail."""
        is_valid, error = ValidationService.validate_email("invalid.email")
        assert is_valid is False
        assert "Invalid email format" in error


class TestValidatePort:
    """Test port validation."""
    
    def test_valid_port(self):
        """Valid port should pass."""
        is_valid, error = ValidationService.validate_port(8000)
        assert is_valid is True
        assert error is None
    
    def test_privileged_port(self):
        """Port < 1024 should fail."""
        is_valid, error = ValidationService.validate_port(80)
        assert is_valid is False
        assert "privileged" in error
    
    def test_port_too_high(self):
        """Port > 65535 should fail."""
        is_valid, error = ValidationService.validate_port(70000)
        assert is_valid is False
        assert "65535" in error
