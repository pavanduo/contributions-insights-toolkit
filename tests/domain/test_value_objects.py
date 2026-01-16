"""Tests for domain value objects."""
import pytest
from datetime import datetime
from src.domain.value_objects.date_range import DateRange


class TestDateRange:
    """Test DateRange value object."""
    
    def test_date_range_creation(self):
        """Test creating a date range."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 12, 31)
        dr = DateRange(start, end)
        assert dr.start == start
        assert dr.end == end
    
    def test_date_range_invalid(self):
        """Test invalid date range raises error."""
        start = datetime(2024, 12, 31)
        end = datetime(2024, 1, 1)
        with pytest.raises(ValueError):
            DateRange(start, end)
    
    def test_date_range_contains(self):
        """Test checking if date is in range."""
        dr = DateRange(datetime(2024, 1, 1), datetime(2024, 12, 31))
        test_date = datetime(2024, 6, 15)
        assert dr.contains(test_date) is True

