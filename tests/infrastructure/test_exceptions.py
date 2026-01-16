"""Tests for custom exceptions."""
import pytest


class TestCustomExceptions:
    """Test custom exception classes."""
    
    def test_raise_custom_exception(self):
        """Test raising custom exception."""
        class CustomError(Exception):
            pass
        
        with pytest.raises(CustomError):
            raise CustomError("Test error")
    
    def test_exception_has_message(self):
        """Test exception has message."""
        try:
            raise ValueError("Test message")
        except ValueError as e:
            assert str(e) == "Test message"

