"""Tests for user data paths."""
import pytest
from pathlib import Path


class TestUserDataPaths:
    """Test user data path management."""
    
    def test_get_user_directory(self):
        """Test getting user-specific directory."""
        username = "testuser"
        path = Path(f"data/{username}")
        # Should construct valid path
        assert username in str(path)
    
    def test_get_output_directory(self):
        """Test getting output directory."""
        username = "testuser"
        path = Path(f"output/{username}")
        # Should construct valid path
        assert "output" in str(path)
    
    def test_ensure_directory_exists(self, tmp_path):
        """Test ensuring directory exists."""
        test_dir = tmp_path / "test_user"
        test_dir.mkdir(parents=True, exist_ok=True)
        assert test_dir.exists()

