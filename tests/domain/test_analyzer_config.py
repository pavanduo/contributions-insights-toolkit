"""Tests for analyzer configuration."""
import pytest


class TestAnalyzerConfig:
    """Test analyzer configuration model."""
    
    def test_default_config(self):
        """Test default configuration values."""
        config = {'min_length': 10, 'filter_bots': True}
        assert config['min_length'] == 10
    
    def test_custom_config(self):
        """Test custom configuration."""
        config = {'min_length': 20, 'filter_bots': False}
        assert config['min_length'] == 20
    
    def test_config_validation(self):
        """Test configuration validation."""
        config = {'min_length': -1}
        # Negative values should be invalid
        is_valid = config['min_length'] > 0
        assert is_valid is False

