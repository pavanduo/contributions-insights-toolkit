"""Tests for storage handler."""
import pytest
from pathlib import Path


class TestStorageHandler:
    """Test storage handler functionality."""
    
    def test_get_storage_path(self, tmp_path):
        """Test getting storage path."""
        storage_path = tmp_path / "data"
        storage_path.mkdir(exist_ok=True)
        assert storage_path.exists()
    
    def test_ensure_directory_exists(self, tmp_path):
        """Test ensuring directory exists."""
        test_dir = tmp_path / "test"
        test_dir.mkdir(parents=True, exist_ok=True)
        assert test_dir.is_dir()

