"""Tests for ValidationService - Updated for exception-based API."""

import pytest
from src.services.core.validation import ValidationService
from src.exceptions import ValidationError


class TestValidateUsername:
    """Test username validation."""
    
    def test_username_with_hyphen(self):
        """Should accept username with hyphen."""
        ValidationService.validate_username('test-user')  # Should not raise
    
    def test_empty_username(self):
        """Should reject empty username."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            ValidationService.validate_username('')
    
    def test_username_too_long(self):
        """Should reject username > 39 chars."""
        with pytest.raises(ValidationError, match="too long"):
            ValidationService.validate_username('a' * 40)
    
    def test_username_invalid_chars(self):
        """Should reject invalid characters."""
        with pytest.raises(ValidationError, match="alphanumeric"):
            ValidationService.validate_username('test@user')
    
    def test_username_starting_hyphen(self):
        """Should reject username starting with hyphen."""
        with pytest.raises(ValidationError, match="cannot start or end"):
            ValidationService.validate_username('-testuser')


class TestValidateDate:
    """Test date validation."""
    
    def test_valid_date(self):
        """Should accept valid date."""
        ValidationService.validate_date('2024-01-01')  # Should not raise
    
    def test_empty_date(self):
        """Should reject empty date."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            ValidationService.validate_date('')
    
    def test_invalid_format(self):
        """Should reject invalid format."""
        with pytest.raises(ValidationError, match="Invalid date format"):
            ValidationService.validate_date('01-01-2024')
    
    def test_invalid_date(self):
        """Should reject invalid date."""
        with pytest.raises(ValidationError, match="Invalid date format"):
            ValidationService.validate_date('2024-13-01')


class TestValidateRepo:
    """Test repository validation."""
    
    def test_valid_repo(self):
        """Should accept valid repo."""
        ValidationService.validate_repo('owner/repo')  # Should not raise
    
    def test_empty_repo(self):
        """Should reject empty repo."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            ValidationService.validate_repo('')
    
    def test_missing_slash(self):
        """Should reject repo without slash."""
        with pytest.raises(ValidationError, match="owner/repo"):
            ValidationService.validate_repo('myrepo')
    
    def test_empty_owner(self):
        """Should reject empty owner."""
        with pytest.raises(ValidationError, match="Both owner and repository"):
            ValidationService.validate_repo('/repo')


class TestValidateEmail:
    """Test email validation."""
    
    def test_valid_email(self):
        """Should accept valid email."""
        ValidationService.validate_email('test@example.com')  # Should not raise
    
    def test_empty_email(self):
        """Should reject empty email."""
        with pytest.raises(ValidationError, match="cannot be empty"):
            ValidationService.validate_email('')
    
    def test_invalid_email(self):
        """Should reject invalid email."""
        with pytest.raises(ValidationError, match="Invalid email format"):
            ValidationService.validate_email('invalid-email')


class TestValidatePort:
    """Test port validation."""
    
    def test_valid_port(self):
        """Should accept valid port."""
        ValidationService.validate_port(8080)  # Should not raise
    
    def test_privileged_port(self):
        """Should reject privileged port."""
        with pytest.raises(ValidationError, match="privileged"):
            ValidationService.validate_port(80)
    
    def test_port_too_high(self):
        """Should reject port > 65535."""
        with pytest.raises(ValidationError, match="65535"):
            ValidationService.validate_port(70000)
