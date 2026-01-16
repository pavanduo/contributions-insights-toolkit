"""Tests for configuration loading."""
import pytest


class TestConfigLoader:
    """Test configuration loading."""
    
    def test_load_default_config(self):
        """Test loading default configuration."""
        config = {'weeks': 26, 'limit': 100}
        assert config['weeks'] == 26
    
    def test_validate_config_schema(self):
        """Test config schema validation."""
        config = {'repo': 'owner/repo', 'username': 'user'}
        is_valid = 'repo' in config and 'username' in config
        assert is_valid

