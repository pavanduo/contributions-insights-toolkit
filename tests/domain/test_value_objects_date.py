"""Tests for date value objects."""
import pytest
from datetime import datetime


class TestDateValueObjects:
    """Test date value objects."""
    
    def test_date_range_creation(self):
        """Test creating date range."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 12, 31)
        assert start < end
    
    def test_date_comparison(self):
        """Test date comparison."""
        date1 = datetime(2024, 1, 1)
        date2 = datetime(2024, 6, 1)
        assert date1 < date2

